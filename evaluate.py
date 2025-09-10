#!/usr/bin/env python3
"""
Evaluation script for the medical conversation AI.
Tests model responses across different personas.
"""

import json
import torch
from generate import MedicalChatBot
from typing import Dict, List
import argparse

class ModelEvaluator:
    """Evaluate trained medical conversation model."""
    
    def __init__(self, model_path: str):
        self.chatbot = MedicalChatBot(model_path)
        self.test_scenarios = [
            "What brings you in today?",
            "How long have you been experiencing these symptoms?",
            "On a scale of 1-10, how would you rate your pain?",
            "Have you taken any medication for this?",
            "Any family history of similar conditions?"
        ]
    
    def load_model(self):
        """Load the trained model."""
        print("Loading model for evaluation...")
        self.chatbot.load_model(use_quantization=True)
    
    def evaluate_persona(self, persona: str) -> Dict:
        """Evaluate responses for a specific persona."""
        print(f"\n🎭 Evaluating: {persona}")
        print("-" * 40)
        
        self.chatbot.current_persona = persona
        self.chatbot.conversation_history = []
        
        results = {
            'persona': persona,
            'responses': [],
            'avg_response_length': 0,
            'persona_consistency': 0
        }
        
        total_length = 0
        
        for i, scenario in enumerate(self.test_scenarios, 1):
            print(f"Test {i}: {scenario}")
            
            try:
                response = self.chatbot.generate_response(scenario, max_length=100)
                print(f"Response: {response}")
                
                results['responses'].append({
                    'input': scenario,
                    'output': response,
                    'length': len(response.split())
                })
                
                total_length += len(response.split())
                
            except Exception as e:
                print(f"❌ Error: {e}")
                results['responses'].append({
                    'input': scenario,
                    'output': f"ERROR: {e}",
                    'length': 0
                })
        
        results['avg_response_length'] = total_length / len(self.test_scenarios)
        print(f"Average response length: {results['avg_response_length']:.1f} words")
        
        return results
    
    def run_full_evaluation(self) -> Dict:
        """Run evaluation across all personas."""
        print("🔬 Starting Full Model Evaluation")
        print("=" * 50)
        
        all_results = {
            'model_path': self.chatbot.model_path,
            'personas': {},
            'summary': {}
        }
        
        for persona in self.chatbot.personas:
            persona_results = self.evaluate_persona(persona)
            all_results['personas'][persona] = persona_results
        
        # Calculate summary statistics
        all_lengths = []
        for persona_data in all_results['personas'].values():
            all_lengths.append(persona_data['avg_response_length'])
        
        all_results['summary'] = {
            'total_personas': len(self.chatbot.personas),
            'total_test_scenarios': len(self.test_scenarios),
            'avg_response_length_overall': sum(all_lengths) / len(all_lengths),
            'min_avg_length': min(all_lengths),
            'max_avg_length': max(all_lengths)
        }
        
        return all_results
    
    def save_results(self, results: Dict, output_file: str = "evaluation_results.json"):
        """Save evaluation results to file."""
        with open(output_file, 'w') as f:
            json.dump(results, f, indent=2)
        print(f"\n💾 Results saved to: {output_file}")

def main():
    parser = argparse.ArgumentParser(description="Evaluate medical conversation AI")
    parser.add_argument("--model_path", type=str, default="medical_chat_model",
                       help="Path to trained model")
    parser.add_argument("--output", type=str, default="evaluation_results.json",
                       help="Output file for results")
    
    args = parser.parse_args()
    
    # Initialize evaluator
    evaluator = ModelEvaluator(args.model_path)
    
    try:
        # Load model
        evaluator.load_model()
        
        # Run evaluation
        results = evaluator.run_full_evaluation()
        
        # Print summary
        print("\n📊 Evaluation Summary")
        print("=" * 30)
        print(f"Total Personas: {results['summary']['total_personas']}")
        print(f"Test Scenarios: {results['summary']['total_test_scenarios']}")
        print(f"Avg Response Length: {results['summary']['avg_response_length_overall']:.1f} words")
        print(f"Length Range: {results['summary']['min_avg_length']:.1f} - {results['summary']['max_avg_length']:.1f} words")
        
        # Save results
        evaluator.save_results(results, args.output)
        
        print("\n✅ Evaluation completed successfully!")
        
    except Exception as e:
        print(f"❌ Evaluation failed: {e}")

if __name__ == "__main__":
    main()
