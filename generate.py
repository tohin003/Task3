#!/usr/bin/env python3
"""
Interactive generation script for trained medical conversation AI.
Allows chatting with different patient personas.
"""

import torch
import json
import argparse
from typing import List, Optional
from transformers import AutoTokenizer, AutoModelForCausalLM, BitsAndBytesConfig
from peft import PeftModel
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class MedicalChatBot:
    """Interactive medical conversation chatbot with persona support."""
    
    def __init__(self, model_path: str, base_model: str = "microsoft/DialoGPT-medium"):
        self.model_path = model_path
        self.base_model = base_model
        self.tokenizer = None
        self.model = None
        self.personas = [
            "Calm Cooperative Patient",
            "Anxious Patient", 
            "Rude/Angry Patient",
            "Overly Detailed Patient",
            "Shy Patient"
        ]
        self.current_persona = None
        self.conversation_history = []
        
    def load_model(self, use_quantization: bool = True):
        """Load the trained model and tokenizer."""
        logger.info(f"Loading model from {self.model_path}")
        
        # Setup quantization for inference
        quantization_config = None
        if use_quantization and torch.cuda.is_available():
            quantization_config = BitsAndBytesConfig(
                load_in_4bit=True,
                bnb_4bit_quant_type="nf4",
                bnb_4bit_compute_dtype=torch.float16,
            )
        
        # Load tokenizer
        self.tokenizer = AutoTokenizer.from_pretrained(self.model_path)
        if self.tokenizer.pad_token is None:
            self.tokenizer.pad_token = self.tokenizer.eos_token
        
        # Load base model
        base_model = AutoModelForCausalLM.from_pretrained(
            self.base_model,
            quantization_config=quantization_config,
            device_map="auto" if torch.cuda.is_available() else None,
            torch_dtype=torch.float16 if torch.cuda.is_available() else torch.float32
        )
        
        # Load LoRA weights
        self.model = PeftModel.from_pretrained(base_model, self.model_path)
        self.model.eval()
        
        logger.info("Model loaded successfully!")
    
    def select_persona(self) -> str:
        """Interactive persona selection."""
        print("\n" + "="*50)
        print("🎭 Available Patient Personas:")
        print("="*50)
        
        for i, persona in enumerate(self.personas, 1):
            print(f"{i}. {persona}")
        
        while True:
            try:
                choice = input(f"\nSelect persona (1-{len(self.personas)}): ").strip()
                if choice.lower() in ['quit', 'exit', 'q']:
                    return None
                
                choice_idx = int(choice) - 1
                if 0 <= choice_idx < len(self.personas):
                    selected_persona = self.personas[choice_idx]
                    print(f"\n✅ Selected persona: {selected_persona}")
                    return selected_persona
                else:
                    print("❌ Invalid choice. Please try again.")
            except (ValueError, KeyboardInterrupt):
                print("❌ Invalid input. Please enter a number or 'quit'.")
    
    def generate_response(self, doctor_input: str, max_length: int = 150) -> str:
        """Generate patient response based on current persona and conversation."""
        # Build conversation context
        context = f"[PERSONA: {self.current_persona}]\n"
        
        # Add conversation history
        for turn in self.conversation_history[-5:]:  # Keep last 5 turns for context
            context += f"Doctor: {turn['doctor']}\nPatient: {turn['patient']}\n"
        
        # Add current doctor input
        context += f"Doctor: {doctor_input}\nPatient:"
        
        # Tokenize input
        inputs = self.tokenizer.encode(context, return_tensors="pt")
        if torch.cuda.is_available():
            inputs = inputs.cuda()
        
        # Generate response
        with torch.no_grad():
            outputs = self.model.generate(
                inputs,
                max_length=inputs.shape[1] + max_length,
                num_return_sequences=1,
                temperature=0.7,
                do_sample=True,
                top_p=0.9,
                pad_token_id=self.tokenizer.eos_token_id,
                eos_token_id=self.tokenizer.eos_token_id,
            )
        
        # Decode response
        full_response = self.tokenizer.decode(outputs[0], skip_special_tokens=True)
        
        # Extract only the new patient response
        patient_response = full_response[len(context):].strip()
        
        # Clean up response
        if "Doctor:" in patient_response:
            patient_response = patient_response.split("Doctor:")[0].strip()
        
        return patient_response
    
    def chat_session(self):
        """Interactive chat session with selected persona."""
        print("\n" + "="*60)
        print(f"🏥 Medical Training Session - {self.current_persona}")
        print("="*60)
        print("💡 Tips:")
        print("  • Type 'quit' or 'exit' to end session")
        print("  • Type 'history' to see conversation history")
        print("  • Type 'persona' to change persona")
        print("  • Type 'save' to save conversation")
        print("-"*60)
        
        while True:
            try:
                # Get doctor input
                doctor_input = input("\n🩺 Doctor: ").strip()
                
                if not doctor_input:
                    continue
                
                # Handle special commands
                if doctor_input.lower() in ['quit', 'exit', 'q']:
                    print("\n👋 Ending chat session...")
                    break
                elif doctor_input.lower() == 'history':
                    self.show_history()
                    continue
                elif doctor_input.lower() == 'persona':
                    new_persona = self.select_persona()
                    if new_persona:
                        self.current_persona = new_persona
                        self.conversation_history = []  # Reset history for new persona
                        print(f"\n🎭 Switched to: {new_persona}")
                    continue
                elif doctor_input.lower() == 'save':
                    self.save_conversation()
                    continue
                
                # Generate patient response
                print("🤖 Thinking...", end="", flush=True)
                patient_response = self.generate_response(doctor_input)
                print("\r" + " "*15 + "\r", end="")  # Clear "thinking" message
                
                # Display response
                print(f"🧑‍⚕️ Patient ({self.current_persona}): {patient_response}")
                
                # Store in conversation history
                self.conversation_history.append({
                    'doctor': doctor_input,
                    'patient': patient_response
                })
                
            except KeyboardInterrupt:
                print("\n\n👋 Chat session interrupted. Goodbye!")
                break
            except Exception as e:
                print(f"\n❌ Error generating response: {e}")
                logger.error(f"Generation error: {e}")
    
    def show_history(self):
        """Display conversation history."""
        if not self.conversation_history:
            print("\n📝 No conversation history yet.")
            return
        
        print(f"\n📝 Conversation History ({self.current_persona}):")
        print("-" * 50)
        for i, turn in enumerate(self.conversation_history, 1):
            print(f"{i}. Doctor: {turn['doctor']}")
            print(f"   Patient: {turn['patient']}")
        print("-" * 50)
    
    def save_conversation(self):
        """Save current conversation to file."""
        if not self.conversation_history:
            print("\n❌ No conversation to save.")
            return
        
        filename = f"conversation_{self.current_persona.replace(' ', '_').lower()}.json"
        
        conversation_data = {
            'persona': self.current_persona,
            'conversation': []
        }
        
        for turn in self.conversation_history:
            conversation_data['conversation'].extend([
                {'speaker': 'Doctor', 'text': turn['doctor']},
                {'speaker': 'Patient', 'text': turn['patient']}
            ])
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(conversation_data, f, indent=2)
        
        print(f"💾 Conversation saved to: {filename}")

def main():
    parser = argparse.ArgumentParser(description="Chat with trained medical AI")
    parser.add_argument("--model_path", type=str, default="medical_chat_model",
                       help="Path to trained model")
    parser.add_argument("--base_model", type=str, default="microsoft/DialoGPT-medium",
                       help="Base model used for training")
    parser.add_argument("--no_quantization", action="store_true",
                       help="Disable quantization for inference")
    
    args = parser.parse_args()
    
    # Initialize chatbot
    chatbot = MedicalChatBot(args.model_path, args.base_model)
    
    try:
        # Load model
        chatbot.load_model(use_quantization=not args.no_quantization)
        
        print("🏥 Medical Training ChatBot")
        print("🤖 AI-powered patient simulation for medical training")
        
        # Main interaction loop
        while True:
            # Select persona
            persona = chatbot.select_persona()
            if persona is None:
                print("\n👋 Goodbye!")
                break
            
            chatbot.current_persona = persona
            chatbot.conversation_history = []
            
            # Start chat session
            chatbot.chat_session()
            
            # Ask if user wants to continue with another persona
            while True:
                continue_chat = input("\n🔄 Start new session? (y/n): ").strip().lower()
                if continue_chat in ['y', 'yes']:
                    break
                elif continue_chat in ['n', 'no']:
                    print("\n👋 Goodbye!")
                    return
                else:
                    print("❌ Please enter 'y' or 'n'")
    
    except Exception as e:
        logger.error(f"Error: {e}")
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    main()
