#!/usr/bin/env python3
"""Test script to verify image generation API is working"""

import requests
import json
from urllib.parse import quote

# Test the image generation URL generation
def test_url_encoding():
    """Test that the URL encoding works properly"""
    prompt = "Professional interior design of a Living Room. Modern style aesthetic. ultra-luxury, high-end premium, expensive designer furniture and decor. Includes elegant furniture pieces. High-end architectural rendering, professional photography, well-lit, natural light, modern craftsmanship, luxury interior design, 4K quality, photorealistic, showcase interior design."
    
    encoded_prompt = quote(prompt)
    poll_url = f"https://image.pollinations.ai/prompt/{encoded_prompt}?width=768&height=768&nologo=true&model=turbo"
    
    print("✓ URL Encoding Test:")
    print(f"  Original prompt length: {len(prompt)}")
    print(f"  Encoded prompt length: {len(encoded_prompt)}")
    print(f"  Full URL length: {len(poll_url)}")
    print(f"  URL (truncated): {poll_url[:100]}...\n")
    
    return poll_url

# Test the backend /api/recommend endpoint
def test_api_recommend():
    """Test the API endpoint directly"""
    print("✓ Testing /api/recommend endpoint:")
    
    # Create a test request (without image data for simplicity)
    test_data = {
        "email": "test@example.com",
        "style": "Modern",
        "roomType": "Living Room",
        "budget": "High",
        "furniture": ["Sofa", "Coffee Table"],
        "image": "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg=="
    }
    
    try:
        response = requests.post('http://127.0.0.1:5000/api/recommend', json=test_data, timeout=10)
        print(f"  Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"  Response keys: {list(data.keys())}")
            
            if 'designed_image' in data and data['designed_image']:
                print(f"  ✓ Designed image URL generated!")
                print(f"    URL (truncated): {data['designed_image'][:80]}...")
                
                # Test if the URL is valid
                if 'pollinations.ai' in data['designed_image']:
                    print(f"    ✓ URL uses Pollinations.ai")
            else:
                print(f"  ✗ No designed_image in response")
                
            if 'ai_suggestion' in data:
                print(f"  ✓ AI suggestion generated: {data['ai_suggestion'][:50]}...")
        else:
            print(f"  Error response: {response.text}\n")
            
    except requests.exceptions.ConnectionError:
        print("  ✗ Cannot connect to backend - make sure Flask is running on http://127.0.0.1:5000")
    except Exception as e:
        print(f"  ✗ Error: {e}")

# Test Pollinations.ai image URL directly
def test_pollinations_url():
    """Test if we can access a Pollinations.ai URL"""
    print("✓ Testing Pollinations.ai image generation:")
    
    prompt = "a modern luxury living room with sofa and coffee table"
    encoded_prompt = quote(prompt)
    url = f"https://image.pollinations.ai/prompt/{encoded_prompt}?width=768&height=768&nologo=true&model=turbo"
    
    print(f"  Testing URL: {url[:80]}...")
    
    try:
        # Use a short timeout
        response = requests.head(url, timeout=5, allow_redirects=True)
        print(f"  Status: {response.status_code}")
        
        if response.status_code == 200:
            print(f"  ✓ Pollinations.ai is accessible!")
        else:
            print(f"  Status: {response.status_code}")
    except Exception as e:
        print(f"  Note: {e}")
        print(f"  (This is OK - we can't test async image generation with HEAD)")

if __name__ == '__main__':
    print("=" * 60)
    print("AI Interior Designer - Image Generation Test")
    print("=" * 60 + "\n")
    
    # Run tests
    test_url_encoding()
    test_api_recommend()
    test_pollinations_url()
    
    print("\n" + "=" * 60)
    print("Test Summary:")
    print("- If all tests pass, the image generation should work")
    print("- Check browser console for detailed logs using F12")
    print("- Try uploading an image in preferences.html")
    print("=" * 60)
