#!/usr/bin/env python3
"""
AI API test script to verify API credentials
"""

import os
from dotenv import load_dotenv
import yaml


def test_gemini():
    """Test Google Gemini API"""
    try:
        import google.generativeai as genai
        
        api_key = os.getenv('GEMINI_API_KEY')
        if not api_key or api_key == 'your_gemini_api_key_here':
            print("  ❌ GEMINI_API_KEY not set in .env file")
            return False
        
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel('gemini-pro')
        
        response = model.generate_content("Say 'hello' if you can read this.")
        
        if response and response.text:
            print("  ✓ Gemini API is working!")
            print(f"    Response: {response.text[:100]}")
            return True
        else:
            print("  ❌ Gemini API returned empty response")
            return False
            
    except ImportError:
        print("  ⚠ google-generativeai not installed")
        return False
    except Exception as e:
        print(f"  ❌ Gemini API error: {e}")
        return False


def test_openai():
    """Test OpenAI API"""
    try:
        from openai import OpenAI
        
        api_key = os.getenv('OPENAI_API_KEY')
        if not api_key or api_key == 'your_openai_api_key_here':
            print("  ❌ OPENAI_API_KEY not set in .env file")
            return False
        
        client = OpenAI(api_key=api_key)
        
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "user", "content": "Say 'hello' if you can read this."}
            ],
            max_tokens=50
        )
        
        if response and response.choices:
            print("  ✓ OpenAI API is working!")
            print(f"    Response: {response.choices[0].message.content[:100]}")
            return True
        else:
            print("  ❌ OpenAI API returned empty response")
            return False
            
    except ImportError:
        print("  ⚠ openai package not installed")
        return False
    except Exception as e:
        print(f"  ❌ OpenAI API error: {e}")
        return False


def test_ai_apis():
    """Test AI API configurations"""
    print("=" * 60)
    print("AI API Test Script")
    print("=" * 60)
    
    # Load environment variables
    load_dotenv()
    
    # Load configuration
    try:
        with open('config.yaml', 'r') as f:
            config = yaml.safe_load(f)
    except Exception as e:
        print(f"\n❌ Error loading config.yaml: {e}")
        return
    
    ai_config = config.get('ai_api', {})
    provider = ai_config.get('provider', 'none')
    
    print(f"\nConfigured provider: {provider}")
    print("\nTesting APIs...\n")
    
    # Test Gemini
    print("Testing Google Gemini API:")
    gemini_ok = test_gemini()
    
    print("\nTesting OpenAI API:")
    openai_ok = test_openai()
    
    # Summary
    print("\n" + "=" * 60)
    print("Summary:")
    print("=" * 60)
    
    if provider == 'gemini':
        if gemini_ok:
            print("✓ Your configured provider (Gemini) is working!")
        else:
            print("❌ Your configured provider (Gemini) has issues")
            print("\nTo fix:")
            print("  1. Get API key from: https://makersuite.google.com/app/apikey")
            print("  2. Copy .env.example to .env")
            print("  3. Add your key: GEMINI_API_KEY=your_key_here")
    
    elif provider == 'openai':
        if openai_ok:
            print("✓ Your configured provider (OpenAI) is working!")
        else:
            print("❌ Your configured provider (OpenAI) has issues")
            print("\nTo fix:")
            print("  1. Get API key from: https://platform.openai.com/api-keys")
            print("  2. Copy .env.example to .env")
            print("  3. Add your key: OPENAI_API_KEY=your_key_here")
    
    elif provider == 'none':
        print("ℹ AI API provider is set to 'none'")
        print("  The system will work without AI features")
        if gemini_ok or openai_ok:
            print("  You can enable AI by changing 'provider' in config.yaml")
    
    else:
        print(f"⚠ Unknown provider: {provider}")
    
    print("=" * 60)


if __name__ == '__main__':
    try:
        test_ai_apis()
    except Exception as e:
        print(f"\nError: {e}")
        import traceback
        traceback.print_exc()
