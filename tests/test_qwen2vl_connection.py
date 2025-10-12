"""
Test LM Studio connection with Qwen2-VL 72B model
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from src.llm.lmstudio_analyzer import LMStudioAnalyzer
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def test_connection():
    """Test basic connection to LM Studio"""
    print("=" * 70)
    print("Testing LM Studio with Qwen2-VL 72B Model")
    print("=" * 70)
    print()
    
    try:
        # Initialize analyzer
        print("🔄 Initializing LM Studio analyzer...")
        analyzer = LMStudioAnalyzer()
        
        print(f"📍 Base URL: {analyzer.base_url}")
        print(f"🤖 Model: {analyzer.model_name}")
        print()
        
        # Check connection
        print("🔍 Checking connection...")
        is_connected = analyzer.check_connection()
        
        if is_connected:
            print("✅ Connection successful!")
            print()
            
            # Test text generation with inspection report
            print("📝 Testing text generation...")
            test_findings = [
                {
                    'type': 'crack',
                    'severity': 'high',
                    'location': 'concrete wall',
                    'description': 'Vertical crack, approximately 2mm wide, extending 1.5 meters'
                },
                {
                    'type': 'spalling',
                    'severity': 'medium',
                    'location': 'ceiling corner',
                    'description': 'Surface deterioration with exposed aggregate'
                }
            ]
            
            building_info = {
                'Building': 'Commercial Office Building',
                'Location': 'Floor 3, Room 301',
                'Inspection Date': '2025-10-12'
            }
            
            result = analyzer.generate_inspection_report(test_findings, building_info)
            
            if result:
                print("✅ Text generation working!")
                print("\n📊 Sample Report:")
                print("-" * 70)
                print(result[:500] + "..." if len(result) > 500 else result)
                print("-" * 70)
            else:
                print("⚠️ Text generation returned empty result")
                
        else:
            print("❌ Connection failed!")
            print("\n🔧 Troubleshooting:")
            print("1. Make sure LM Studio is running")
            print("2. Check that qwen2-vl-72b-instruct:4 is loaded in LM Studio")
            print("3. Verify the server is running on http://192.168.2.132:1234")
            print("4. Check firewall settings")
            
    except Exception as e:
        print(f"❌ Error: {e}")
        print("\n🔧 Troubleshooting:")
        print("1. Ensure LM Studio is running")
        print("2. Load the model: qwen2-vl-72b-instruct:4")
        print("3. Start the local server in LM Studio")
        print("4. Check the base URL in .env file")
        return False
    
    print()
    print("=" * 70)
    print("✅ Test Complete!")
    print("=" * 70)
    return True

if __name__ == "__main__":
    test_connection()
