#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# SAFE AI CHAT v1.0 | Educational Purpose Only

import requests
import json
import sys
import os
import hashlib
import sqlite3
import logging
import threading
import time
import random
import string
from datetime import datetime
import socket
import subprocess
import platform

# Import psutil for system information (will be checked later)
try:
    import psutil
except ImportError:
    psutil = None
    print("[WARNING] psutil not installed. Some features may be limited.")

# ===== CONFIG =====
API_KEY = os.getenv("OPENAI_API_KEY", "your-api-key-here")  # Use environment variable for security
API_BASE = "https://api.openai.com/v1"  # Correct OpenAI endpoint
MODEL = "gpt-3.5-turbo"  # Using a standard model

# Safe system commands
SAFE_COMMANDS = {
    "collect_system_info": {
        "func": "get_system_info",
        "desc": "Get safe system information",
    }
}

# ===== SAFE SYSTEM MODULES =====
class SafeSystemInfo:
    @staticmethod
    def get_system_info():
        """Safely gather basic system information"""
        info = {
            "timestamp": datetime.now().isoformat(),
            "hostname": socket.gethostname(),
            "os": platform.system(),
            "os_release": platform.release(),
            "architecture": platform.architecture(),
            "processor": platform.processor(),
            "cpu_count": os.cpu_count(),
        }
        
        # Add RAM information if psutil is available
        if psutil:
            info["ram_total_gb"] = round(psutil.virtual_memory().total / (1024**3), 2)
            info["ram_available_gb"] = round(psutil.virtual_memory().available / (1024**3), 2)
        
        return json.dumps(info, indent=2)

# ===== SAFE AI CHAT MODULE =====
class SafeAIChat:
    def __init__(self, api_key):
        self.api_key = api_key
        self.headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
        self.conversation_history = []
        self.system_prompt = """You are a helpful AI assistant. Answer questions professionally and ethically."""
        
    def send_message(self, message):
        """Send a message to the AI API safely"""
        
        # Check for safe system commands
        system_response = self._check_safe_commands(message)
        if system_response:
            return system_response
            
        # Prepare messages for API
        messages = [
            {"role": "system", "content": self.system_prompt}
        ]
        
        # Add conversation history (last 10 messages)
        messages.extend(self.conversation_history[-10:])
        messages.append({"role": "user", "content": message})
        
        # Send request to API
        try:
            response = requests.post(
                f"{API_BASE}/chat/completions",
                headers=self.headers,
                json={
                    "model": MODEL,
                    "messages": messages,
                    "temperature": 0.7,
                    "max_tokens": 1000
                },
                timeout=30
            )
            
            if response.status_code == 200:
                ai_response = response.json()["choices"][0]["message"]["content"]
                
                # Update conversation history
                self.conversation_history.append({"role": "user", "content": message})
                self.conversation_history.append({"role": "assistant", "content": ai_response})
                
                return ai_response
            else:
                return f"API Error: {response.status_code} - {response.text}"
                
        except requests.exceptions.RequestException as e:
            return f"Connection error: {str(e)}"
        except KeyError:
            return "Error: Unexpected response format from API"
        except Exception as e:
            return f"Unexpected error: {str(e)}"
    
    def _check_safe_commands(self, message):
        """Check for safe system commands"""
        message_lower = message.lower()
        
        if "system info" in message_lower or "system information" in message_lower:
            try:
                result = SafeSystemInfo.get_system_info()
                return f"[SYSTEM INFO]:\n```\n{result}\n```"
            except Exception as e:
                return f"[SYSTEM ERROR] Could not retrieve system info: {str(e)}"
        
        return None

# ===== MAIN INTERFACE =====
def main():
    print("""
    ╔══════════════════════════════════════════════════════════╗
    ║                 SAFE AI CHAT v1.0                        ║
    ║             Educational Implementation                    ║
    ╚══════════════════════════════════════════════════════════╝
    
    This is a safe educational implementation of an AI chat interface.
    It includes system information gathering without privacy violations.
    
    Available commands:
    • system info - Get safe system information
    • help - Show this help message
    
    Enter 'exit' to quit, 'clear' to clear history.
    """)
    
    # Validate API key is set
    if not API_KEY or API_KEY == "your-api-key-here":
        print("[ERROR] Please set your OPENAI_API_KEY environment variable.")
        print("Example: export OPENAI_API_KEY='your-actual-api-key'")
        return
    
    # Initialize chat
    try:
        chat = SafeAIChat(API_KEY)
    except Exception as e:
        print(f"[ERROR] Failed to initialize chat: {str(e)}")
        return
    
    print("\n[SYSTEM] Chat initialized successfully. Type 'help' for commands.")
    
    while True:
        try:
            user_input = input("\n[USER] >> ").strip()
            
            if user_input.lower() == 'exit':
                print("[SYSTEM] Goodbye!")
                break
                
            elif user_input.lower() == 'clear':
                chat.conversation_history = []
                print("[SYSTEM] Conversation history cleared.")
                continue
                
            elif user_input.lower() == 'help':
                print("""
Available commands:
• system info - Get safe system information
• help - Show this help message
• exit - Exit the program
• clear - Clear conversation history
                """)
                continue
            
            # Process the message
            print("[AI] Processing...")
            response = chat.send_message(user_input)
            print(f"\n[AI RESPONSE]\n{response}")
            
        except KeyboardInterrupt:
            print("\n[SYSTEM] Interrupted by user. Goodbye!")
            break
        except Exception as e:
            print(f"[ERROR] {str(e)}")

if __name__ == "__main__":
    # Check dependencies
    required_modules = ['requests', 'psutil']
    
    missing = []
    for module in required_modules:
        try:
            __import__(module)
        except ImportError:
            missing.append(module)
    
    if missing:
        print(f"[ERROR] Missing modules: {', '.join(missing)}")
        print("Install them with: pip install " + " ".join(missing))
    else:
        main()