#!/usr/bin/env python3
"""
Fine-tuning script for medical conversation AI using LoRA/QLoRA.
Supports multiple patient personas for VR medical training.
"""

import json
import torch
import logging
from typing import Dict, List, Tuple
from dataclasses import dataclass, field
from transformers import (
    AutoTokenizer, AutoModelForCausalLM, BitsAndBytesConfig,
    TrainingArguments, Trainer, DataCollatorForLanguageModeling
)
from peft import LoraConfig, get_peft_model, TaskType, PeftModel
from datasets import Dataset
import argparse
import os
from pathlib import Path

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class ModelConfig:
    """Configuration for model and training parameters."""
    model_name: str = "microsoft/DialoGPT-medium"  # Lightweight conversational model
    max_length: int = 512
    learning_rate: float = 1e-4
    num_epochs: int = 3
    batch_size: int = 4
    gradient_accumulation_steps: int = 4
    warmup_steps: int = 100
    logging_steps: int = 10
    save_steps: int = 500
    output_dir: str = "medical_chat_model"
    use_quantization: bool = True

class MedicalConversationTrainer:
    """Trainer class for medical conversation AI."""
    
    def __init__(self, config: ModelConfig):
        self.config = config
        self.tokenizer = None
        self.model = None
        self.dataset = None
        
    def load_data(self, data_path: str) -> Dict:
        """Load and parse conversation data."""
        logger.info(f"Loading data from {data_path}")
        
        with open(data_path, 'r', encoding='utf-8') as f:
            raw_data = json.load(f)
        
        # Process conversations into training format
        processed_conversations = []
        
        for conversation_group in raw_data:
            persona = conversation_group['persona']
            conversation = conversation_group['conversation']
            
            # Convert each conversation into a training example
            full_conversation = ""
            for turn in conversation:
                speaker = turn['speaker']
                text = turn['text']
                full_conversation += f"{speaker}: {text}\n"
            
            # Add persona information at the beginning
            training_text = f"[PERSONA: {persona}]\n{full_conversation}"
            processed_conversations.append({
                'text': training_text,
                'persona': persona
            })
        
        logger.info(f"Processed {len(processed_conversations)} conversations")
        return processed_conversations
    
    def create_dataset(self, conversations: List[Dict]) -> Dataset:
        """Create HuggingFace dataset from conversations."""
        def tokenize_function(examples):
            # Tokenize the conversations
            tokenized = self.tokenizer(
                examples['text'],
                truncation=True,
                padding=True,
                max_length=self.config.max_length,
                return_tensors="pt"
            )
            
            # For language modeling, labels are the same as input_ids
            tokenized['labels'] = tokenized['input_ids'].clone()
            return tokenized
        
        # Create dataset
        dataset = Dataset.from_list(conversations)
        tokenized_dataset = dataset.map(tokenize_function, batched=True)
        
        return tokenized_dataset
    
    def setup_model_and_tokenizer(self):
        """Initialize model and tokenizer with optional quantization."""
        logger.info(f"Loading model: {self.config.model_name}")
        
        # Setup quantization config if enabled
        quantization_config = None
        if self.config.use_quantization:
            quantization_config = BitsAndBytesConfig(
                load_in_4bit=True,
                bnb_4bit_quant_type="nf4",
                bnb_4bit_compute_dtype=torch.float16,
                bnb_4bit_use_double_quant=True,
            )
        
        # Load tokenizer
        self.tokenizer = AutoTokenizer.from_pretrained(self.config.model_name)
        
        # Add special tokens for medical context
        special_tokens = {
            "additional_special_tokens": [
                "[PERSONA: Calm Cooperative Patient]",
                "[PERSONA: Anxious Patient]", 
                "[PERSONA: Rude/Angry Patient]",
                "[PERSONA: Overly Detailed Patient]",
                "[PERSONA: Shy Patient]"
            ]
        }
        self.tokenizer.add_special_tokens(special_tokens)
        
        # Ensure pad token is set
        if self.tokenizer.pad_token is None:
            self.tokenizer.pad_token = self.tokenizer.eos_token
        
        # Load model
        self.model = AutoModelForCausalLM.from_pretrained(
            self.config.model_name,
            quantization_config=quantization_config,
            device_map="auto" if torch.cuda.is_available() else None,
            torch_dtype=torch.float16 if torch.cuda.is_available() else torch.float32
        )
        
        # Resize token embeddings for new special tokens
        self.model.resize_token_embeddings(len(self.tokenizer))
        
        # Setup LoRA configuration
        lora_config = LoraConfig(
            task_type=TaskType.CAUSAL_LM,
            inference_mode=False,
            r=16,
            lora_alpha=32,
            lora_dropout=0.1,
            target_modules=["q_proj", "v_proj", "k_proj", "o_proj"]
        )
        
        # Apply LoRA to model
        self.model = get_peft_model(self.model, lora_config)
        self.model.print_trainable_parameters()
    
    def train(self, dataset: Dataset):
        """Train the model using the prepared dataset."""
        logger.info("Starting training...")
        
        # Training arguments
        training_args = TrainingArguments(
            output_dir=self.config.output_dir,
            overwrite_output_dir=True,
            num_train_epochs=self.config.num_epochs,
            per_device_train_batch_size=self.config.batch_size,
            gradient_accumulation_steps=self.config.gradient_accumulation_steps,
            learning_rate=self.config.learning_rate,
            warmup_steps=self.config.warmup_steps,
            logging_steps=self.config.logging_steps,
            save_steps=self.config.save_steps,
            save_total_limit=2,
            prediction_loss_only=True,
            remove_unused_columns=False,
            fp16=torch.cuda.is_available(),
            gradient_checkpointing=True,
        )
        
        # Data collator
        data_collator = DataCollatorForLanguageModeling(
            tokenizer=self.tokenizer,
            mlm=False,
        )
        
        # Initialize trainer
        trainer = Trainer(
            model=self.model,
            args=training_args,
            data_collator=data_collator,
            train_dataset=dataset,
        )
        
        # Train the model
        trainer.train()
        
        # Save the final model
        trainer.save_model()
        self.tokenizer.save_pretrained(self.config.output_dir)
        
        logger.info(f"Training completed. Model saved to {self.config.output_dir}")

def main():
    parser = argparse.ArgumentParser(description="Train medical conversation AI")
    parser.add_argument("--data_path", type=str, default="data/conversations.json",
                       help="Path to conversation data")
    parser.add_argument("--model_name", type=str, default="microsoft/DialoGPT-medium",
                       help="Base model to fine-tune")
    parser.add_argument("--output_dir", type=str, default="medical_chat_model",
                       help="Output directory for trained model")
    parser.add_argument("--epochs", type=int, default=3, help="Number of training epochs")
    parser.add_argument("--batch_size", type=int, default=4, help="Training batch size")
    parser.add_argument("--learning_rate", type=float, default=1e-4, help="Learning rate")
    parser.add_argument("--no_quantization", action="store_true", 
                       help="Disable 4-bit quantization")
    
    args = parser.parse_args()
    
    # Create config
    config = ModelConfig(
        model_name=args.model_name,
        output_dir=args.output_dir,
        num_epochs=args.epochs,
        batch_size=args.batch_size,
        learning_rate=args.learning_rate,
        use_quantization=not args.no_quantization
    )
    
    # Initialize trainer
    trainer = MedicalConversationTrainer(config)
    
    # Load and process data
    conversations = trainer.load_data(args.data_path)
    
    # Setup model and tokenizer
    trainer.setup_model_and_tokenizer()
    
    # Create dataset
    dataset = trainer.create_dataset(conversations)
    
    # Train the model
    trainer.train(dataset)
    
    print(f"✅ Training completed successfully!")
    print(f"📁 Model saved to: {config.output_dir}")
    print(f"🚀 Run generate.py to test the trained model")

if __name__ == "__main__":
    main()
