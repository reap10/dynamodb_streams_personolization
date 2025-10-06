#!/usr/bin/env python3
"""
DynamoDB Real-time Streams + AI Demo
Shows data flowing to AI in real-time for dynamic personalization
"""

import streamlit as st
import json
import time
import random
from datetime import datetime, timedelta
from typing import Dict, List, Any
import boto3

# Simulated user behavior data
USER_BEHAVIORS = {
    'view_product': {'weight': 1, 'description': 'Viewed product'},
    'add_to_cart': {'weight': 3, 'description': 'Added to cart'},
    'purchase': {'weight': 5, 'description': 'Purchased item'},
    'search': {'weight': 2, 'description': 'Searched for'},
    'wishlist': {'weight': 2, 'description': 'Added to wishlist'},
    'review': {'weight': 4, 'description': 'Reviewed product'},
    'question': {'weight': 4, 'description': 'Asked question'}  # Increased weight for questions
}

# Product categories for behavior simulation
PRODUCT_CATEGORIES = [
    'electronics', 'clothing', 'books', 'home', 'sports', 
    'beauty', 'automotive', 'toys', 'food', 'health'
]

# Generate comprehensive Amazon-like product catalog
def generate_product_catalog():
    """Generate 6000+ products similar to Amazon.com"""
    import random
    
    categories = {
        'electronics': {
            'products': ['iPhone', 'Samsung Galaxy', 'iPad', 'MacBook', 'Dell Laptop', 'HP Printer', 'Canon Camera', 'Sony TV', 'Nintendo Switch', 'PlayStation', 'Xbox', 'AirPods', 'Beats Headphones', 'Kindle', 'Echo Dot', 'Fire TV Stick', 'Apple Watch', 'Fitbit', 'GoPro', 'Drone'],
            'price_range': (29.99, 2999.99)
        },
        'clothing': {
            'products': ['Levi Jeans', 'Nike T-Shirt', 'Adidas Hoodie', 'Calvin Klein Underwear', 'Tommy Hilfiger Shirt', 'Polo Ralph Lauren', 'Under Armour Shorts', 'Puma Tracksuit', 'Champion Sweatshirt', 'Hanes Socks', 'Fruit of the Loom', 'Gildan Tee', 'Carhartt Jacket', 'Dickies Pants', 'Wrangler Jeans', 'Lee Denim', 'Gap Khakis', 'Old Navy Dress', 'Banana Republic Blazer', 'J.Crew Sweater'],
            'price_range': (9.99, 299.99)
        },
        'home': {
            'products': ['KitchenAid Mixer', 'Instant Pot', 'Ninja Blender', 'Keurig Coffee Maker', 'Dyson Vacuum', 'Roomba', 'Air Fryer', 'Slow Cooker', 'Rice Cooker', 'Toaster Oven', 'Microwave', 'Dishwasher', 'Washing Machine', 'Dryer', 'Refrigerator', 'Mattress', 'Pillow', 'Bedding Set', 'Curtains', 'Lamp'],
            'price_range': (19.99, 1999.99)
        },
        'books': {
            'products': ['Harry Potter', 'Lord of the Rings', 'Game of Thrones', 'The Alchemist', 'To Kill a Mockingbird', 'Pride and Prejudice', '1984', 'The Great Gatsby', 'Cookbook', 'Self-Help Book', 'Biography', 'History Book', 'Science Fiction', 'Romance Novel', 'Mystery Thriller', 'Children Book', 'Textbook', 'Art Book', 'Travel Guide', 'Dictionary'],
            'price_range': (7.99, 89.99)
        },
        'sports': {
            'products': ['Nike Shoes', 'Adidas Sneakers', 'Basketball', 'Soccer Ball', 'Tennis Racket', 'Golf Clubs', 'Yoga Mat', 'Dumbbells', 'Treadmill', 'Exercise Bike', 'Resistance Bands', 'Protein Powder', 'Water Bottle', 'Gym Bag', 'Running Watch', 'Fitness Tracker', 'Swim Goggles', 'Baseball Glove', 'Football Helmet', 'Skateboard'],
            'price_range': (12.99, 899.99)
        },
        'beauty': {
            'products': ['Moisturizer', 'Sunscreen', 'Shampoo', 'Conditioner', 'Face Wash', 'Makeup Kit', 'Lipstick', 'Foundation', 'Mascara', 'Perfume', 'Cologne', 'Hair Dryer', 'Straightener', 'Curling Iron', 'Nail Polish', 'Skincare Set', 'Anti-Aging Cream', 'Serum', 'Toner', 'Cleanser'],
            'price_range': (8.99, 199.99)
        },
        'automotive': {
            'products': ['Car Charger', 'Phone Mount', 'Dash Cam', 'Car Cover', 'Floor Mats', 'Seat Covers', 'Air Freshener', 'Jumper Cables', 'Tire Pressure Gauge', 'Car Vacuum', 'Wax', 'Polish', 'Oil Filter', 'Brake Pads', 'Windshield Wipers', 'Battery', 'Spark Plugs', 'GPS Navigator', 'Backup Camera', 'Car Alarm'],
            'price_range': (9.99, 499.99)
        },
        'toys': {
            'products': ['LEGO Set', 'Barbie Doll', 'Hot Wheels', 'Nerf Gun', 'Board Game', 'Puzzle', 'Action Figure', 'Stuffed Animal', 'Remote Control Car', 'Drone Toy', 'Building Blocks', 'Art Supplies', 'Coloring Book', 'Play-Doh', 'Slime Kit', 'Science Kit', 'Magic Set', 'Musical Instrument', 'Bike', 'Scooter'],
            'price_range': (5.99, 299.99)
        },
        'food': {
            'products': ['Organic Honey', 'Olive Oil', 'Pasta', 'Rice', 'Quinoa', 'Protein Bar', 'Granola', 'Nuts', 'Dried Fruit', 'Tea', 'Coffee', 'Spices', 'Sauce', 'Snacks', 'Candy', 'Chocolate', 'Energy Drink', 'Vitamin Water', 'Kombucha', 'Jerky'],
            'price_range': (3.99, 79.99)
        },
        'health': {
            'products': ['Multivitamin', 'Vitamin D', 'Omega-3', 'Probiotics', 'Protein Powder', 'Creatine', 'BCAA', 'Pre-Workout', 'Melatonin', 'Turmeric', 'Magnesium', 'Zinc', 'Iron', 'Calcium', 'Biotin', 'Collagen', 'Glucosamine', 'CoQ10', 'Fish Oil', 'Ashwagandha'],
            'price_range': (9.99, 89.99)
        }
    }
    
    products = []
    product_id = 1
    
    # Generate products for each category
    for category, data in categories.items():
        base_products = data['products']
        price_min, price_max = data['price_range']
        
        # Generate variations for each base product
        for base_product in base_products:
            for i in range(30):  # 30 variations per base product
                variations = ['Pro', 'Plus', 'Max', 'Mini', 'Lite', 'Premium', 'Deluxe', 'Standard', 'Basic', 'Advanced']
                colors = ['Black', 'White', 'Blue', 'Red', 'Green', 'Gray', 'Silver', 'Gold', 'Pink', 'Purple']
                sizes = ['Small', 'Medium', 'Large', 'XL', 'XXL', '32GB', '64GB', '128GB', '256GB', '512GB']
                
                # Create product variations
                variation = random.choice(variations) if random.random() > 0.3 else ''
                color = random.choice(colors) if random.random() > 0.5 else ''
                size = random.choice(sizes) if random.random() > 0.7 else ''
                
                # Build product name
                name_parts = [base_product]
                if variation: name_parts.append(variation)
                if color: name_parts.append(color)
                if size: name_parts.append(size)
                
                product_name = ' '.join(name_parts)
                
                # Generate realistic price
                base_price = random.uniform(price_min, price_max)
                if 'Pro' in variation or 'Premium' in variation or 'Deluxe' in variation:
                    base_price *= 1.3
                elif 'Basic' in variation or 'Lite' in variation:
                    base_price *= 0.7
                
                # Generate rating
                rating = round(random.uniform(3.0, 5.0), 1)
                
                products.append({
                    'id': f'p{product_id}',
                    'name': product_name,
                    'category': category,
                    'price': round(base_price, 2),
                    'rating': rating,
                    'brand': base_product.split()[0] if ' ' in base_product else 'Generic'
                })
                
                product_id += 1
                
                # Stop at 6000 products
                if product_id > 6000:
                    return products
    
    return products

# Generate the product catalog
SAMPLE_PRODUCTS = generate_product_catalog()

# Extended user list
USER_LIST = [
    "user_alice", "user_bob", "user_charlie", "user_diana", 
    "user_eve", "user_frank", "user_grace", "user_henry"
]

# Fake historical data (simulating DynamoDB table)
FAKE_HISTORY = {
    'user_alice': {
        'conversations': [
            {'date': '2024-01-10', 'query': 'Show me electronics', 'response': 'Here are some great electronics for you!'},
            {'date': '2024-01-12', 'query': 'What about fitness gear?', 'response': 'Based on your interest in electronics, here are some tech-enabled fitness products.'}
        ],
        'past_behaviors': [
            {'date': '2024-01-08', 'behavior': 'purchase', 'product': 'Wireless Headphones', 'category': 'electronics'},
            {'date': '2024-01-09', 'behavior': 'view_product', 'product': 'Smartphone', 'category': 'electronics'},
            {'date': '2024-01-11', 'behavior': 'add_to_cart', 'product': 'Gaming Mouse', 'category': 'electronics'}
        ]
    },
    'user_bob': {
        'conversations': [
            {'date': '2024-01-05', 'query': 'I need sports equipment', 'response': 'Great! Here are some sports products perfect for you.'},
            {'date': '2024-01-07', 'query': 'Any health supplements?', 'response': 'Based on your sports interest, here are some health products.'}
        ],
        'past_behaviors': [
            {'date': '2024-01-04', 'behavior': 'purchase', 'product': 'Running Shoes', 'category': 'sports'},
            {'date': '2024-01-06', 'behavior': 'wishlist', 'product': 'Yoga Mat', 'category': 'sports'},
            {'date': '2024-01-08', 'behavior': 'purchase', 'product': 'Protein Powder', 'category': 'health'}
        ]
    },
    'user_charlie': {
        'conversations': [
            {'date': '2024-01-03', 'query': 'Looking for home items', 'response': 'Here are some excellent home products for you!'},
        ],
        'past_behaviors': [
            {'date': '2024-01-02', 'behavior': 'view_product', 'product': 'Coffee Maker', 'category': 'home'},
            {'date': '2024-01-04', 'behavior': 'add_to_cart', 'product': 'Cookbook', 'category': 'books'}
        ]
    },
    'user_diana': {
        'conversations': [],
        'past_behaviors': [
            {'date': '2024-01-01', 'behavior': 'view_product', 'product': 'Skincare Set', 'category': 'beauty'}
        ]
    },
    'user_eve': {'conversations': [], 'past_behaviors': []},
    'user_frank': {'conversations': [], 'past_behaviors': []},
    'user_grace': {'conversations': [], 'past_behaviors': []},
    'user_henry': {'conversations': [], 'past_behaviors': []}
}

def get_bedrock_client():
    """Initialize Bedrock client"""
    try:
        return boto3.client('bedrock-runtime', region_name='us-east-1')
    except Exception:
        return None

def generate_simulated_response(prompt, user_profile=None):
    """Generate simulated AI response based on user profile"""
    responses = {
        'product': [
            "Based on your recent activity, I recommend exploring our electronics section with premium headphones and smart devices.",
            "Your engagement with sports products suggests you'd love our fitness tracker and workout gear collection.",
            "Given your interest in home items, consider our smart home bundle with coffee makers and kitchen appliances.",
            "Your book browsing history indicates you might enjoy our latest bestsellers and educational content.",
            "Based on your beauty product views, here are some skincare sets and premium cosmetics perfect for you."
        ],
        'general': [
            "Our return policy allows 30 days for most items with original packaging and receipt.",
            "Standard shipping typically takes 3-5 business days, with express options available.",
            "Yes, we offer 24/7 customer support via chat, email, and phone for all your needs.",
            "We accept all major credit cards, PayPal, Apple Pay, and Amazon Pay for your convenience.",
            "You can track your order using the tracking number sent to your email after purchase.",
            "Our loyalty program offers points for every purchase, exclusive discounts, and early access to sales."
        ]
    }
    
    # Determine response type
    if 'recommend' in prompt.lower() or 'suggest' in prompt.lower() or 'product' in prompt.lower():
        base_responses = responses['product']
    else:
        base_responses = responses['general']
    
    # Add personalization if user profile available
    response = random.choice(base_responses)
    
    if user_profile and 'top_categories' in user_profile and user_profile['top_categories']:
        top_category = user_profile['top_categories'][0][0]
        if top_category in response.lower():
            response += f" Your strong preference for {top_category} makes these recommendations especially relevant."
        else:
            response += f" Given your interest in {top_category}, you might also explore related items in that category."
    
    return response

def call_llm(prompt, use_real_llm=True, user_profile=None):
    """Call AWS Bedrock LLM or return simulated response"""
    if not use_real_llm:
        return generate_simulated_response(prompt, user_profile)
    
    bedrock = get_bedrock_client()
    if not bedrock:
        return generate_simulated_response(prompt, user_profile)
    
    try:
        body = json.dumps({
            "anthropic_version": "bedrock-2023-05-31",
            "max_tokens": 200,
            "messages": [{"role": "user", "content": prompt}]
        })
        
        response = bedrock.invoke_model(
            modelId="anthropic.claude-3-haiku-20240307-v1:0",
            body=body
        )
        
        response_body = json.loads(response['body'].read())
        return response_body['content'][0]['text']
        
    except Exception:
        return generate_simulated_response(prompt, user_profile)

def simulate_stream_event(user_id: str, behavior_type: str, product_id: str = None):
    """Simulate a DynamoDB Stream event"""
    timestamp = datetime.now()
    
    if not product_id:
        product_id = random.choice(SAMPLE_PRODUCTS)['id']
    
    event = {
        'eventName': 'INSERT',
        'eventSource': 'aws:dynamodb',
        'eventVersion': '1.1',
        'dynamodb': {
            'Keys': {
                'user_id': {'S': user_id},
                'timestamp': {'S': timestamp.isoformat()}
            },
            'NewImage': {
                'user_id': {'S': user_id},
                'timestamp': {'S': timestamp.isoformat()},
                'behavior_type': {'S': behavior_type},
                'product_id': {'S': product_id},
                'weight': {'N': str(USER_BEHAVIORS[behavior_type]['weight'])},
                'session_id': {'S': f"session_{random.randint(1000, 9999)}"}
            }
        }
    }
    return event

def process_stream_for_ai(events: List[Dict]) -> Dict:
    """Process stream events to generate AI context"""
    user_profile = {
        'total_interactions': len(events),
        'category_preferences': {},
        'behavior_patterns': {},
        'recent_products': [],
        'engagement_score': 0
    }
    
    for event in events:
        if 'dynamodb' in event and 'NewImage' in event['dynamodb']:
            data = event['dynamodb']['NewImage']
            
            # Extract behavior
            behavior = data.get('behavior_type', {}).get('S', '')
            product_id = data.get('product_id', {}).get('S', '')
            weight = int(data.get('weight', {}).get('N', '1'))
            
            # Handle question events
            if behavior == 'question':
                question_text = data.get('question_text', {}).get('S', '')
                user_profile['recent_questions'] = user_profile.get('recent_questions', [])
                user_profile['recent_questions'].append(question_text)
                user_profile['recent_questions'] = user_profile['recent_questions'][-3:]  # Keep last 3
            
            # Update behavior patterns
            if behavior in user_profile['behavior_patterns']:
                user_profile['behavior_patterns'][behavior] += 1
            else:
                user_profile['behavior_patterns'][behavior] = 1
            
            # Find product and update category preferences
            product = next((p for p in SAMPLE_PRODUCTS if p['id'] == product_id), None)
            if product:
                category = product['category']
                if category in user_profile['category_preferences']:
                    user_profile['category_preferences'][category] += weight
                else:
                    user_profile['category_preferences'][category] = weight
                
                user_profile['recent_products'].append(product['name'])
            
            # Update engagement score
            user_profile['engagement_score'] += weight
    
    # Keep only recent products (last 5)
    user_profile['recent_products'] = user_profile['recent_products'][-5:]
    
    # Sort categories by preference
    user_profile['top_categories'] = sorted(
        user_profile['category_preferences'].items(), 
        key=lambda x: x[1], 
        reverse=True
    )[:3]
    
    return user_profile

def generate_ai_response(question: str, question_type: str, user_profile: Dict = None, user_id: str = None, include_history: bool = False, include_conversations: bool = False, use_real_llm: bool = True) -> str:
    """Generate AI response based on question type and available data"""
    
    if question_type == "product":
        # Product recommendation with DynamoDB context
        prompt_parts = [f"User Question: '{question}'\n"]
        prompt_parts.append("You are a shopping assistant with access to user behavior data. Provide personalized product recommendations.\n")
        
        # Add current session data
        if user_profile:
            prompt_parts.append(f"\nCurrent Session Data:")
            if 'total_interactions' in user_profile:
                prompt_parts.append(f"- Total Interactions: {user_profile['total_interactions']}")
            if 'engagement_score' in user_profile:
                prompt_parts.append(f"- Engagement Score: {user_profile['engagement_score']}")
            if 'top_categories' in user_profile:
                prompt_parts.append(f"- Top Categories: {[cat for cat, score in user_profile['top_categories']]}")
            if 'recent_products' in user_profile:
                prompt_parts.append(f"- Recent Products: {user_profile['recent_products'][-3:]}")
            if 'behavior_patterns' in user_profile:
                prompt_parts.append(f"- Behavior Patterns: {user_profile['behavior_patterns']}")
        
        # Add historical data if requested
        if user_id and include_history and user_id in FAKE_HISTORY:
            history = FAKE_HISTORY[user_id]
            if history['past_behaviors']:
                prompt_parts.append(f"\nHistorical Purchase Data:")
                for behavior in history['past_behaviors'][-5:]:
                    prompt_parts.append(f"- {behavior['date']}: {behavior['behavior']} {behavior['product']} ({behavior['category']})")
        
        # Add conversation history if requested
        if user_id and include_conversations and user_id in FAKE_HISTORY:
            history = FAKE_HISTORY[user_id]
            if history['conversations']:
                prompt_parts.append(f"\nPrevious Conversations:")
                for conv in history['conversations'][-3:]:
                    prompt_parts.append(f"- {conv['date']}: User asked '{conv['query']}'")
        
        prompt_parts.append("\nProvide personalized recommendations based on this data. Keep response concise.")
        
    else:
        # General question - pure LLM response without DynamoDB data
        prompt_parts = [f"User Question: '{question}'\n"]
        prompt_parts.append("You are a helpful shopping assistant. Answer this general question about shopping, policies, or services.")
        prompt_parts.append("Do not reference any specific user data or purchase history.")
        prompt_parts.append("Provide a helpful, professional response. Keep it concise.")
    
    prompt = "\n".join(prompt_parts)
    return call_llm(prompt, use_real_llm, user_profile)

def generate_ai_recommendations(user_profile: Dict, user_id: str = None, include_history: bool = False, include_conversations: bool = False, use_real_llm: bool = True) -> str:
    """Legacy function for backward compatibility"""
    return generate_ai_response(
        "What products do you recommend for me?", 
        "product", 
        user_profile, 
        user_id, 
        include_history, 
        include_conversations,
        use_real_llm
    )

# Streamlit App Configuration
st.set_page_config(
    page_title="DynamoDB Real-time Streams to personalize AI Recomendations",
    page_icon="⚡",
    layout="wide"
)

# Custom CSS for dark theme compatibility
st.markdown("""
<style>
.stream-event {
    background: rgba(33, 150, 243, 0.1);
    color: var(--text-color);
    padding: 12px;
    border-radius: 8px;
    margin: 8px 0;
    border-left: 4px solid #2196f3;
    border: 1px solid rgba(33, 150, 243, 0.3);
}
.stream-event strong {
    color: #2196f3;
    font-weight: 600;
}
.stream-event small {
    color: rgba(255, 255, 255, 0.7);
    opacity: 0.8;
}
.ai-response {
    background: rgba(156, 39, 176, 0.1);
    color: var(--text-color);
    padding: 16px;
    border-radius: 10px;
    border-left: 4px solid #9c27b0;
    border: 1px solid rgba(156, 39, 176, 0.3);
    font-size: 14px;
    line-height: 1.6;
}
.metric-card {
    background: rgba(248, 249, 250, 0.05);
    padding: 15px;
    border-radius: 8px;
    text-align: center;
    border: 1px solid rgba(255, 255, 255, 0.1);
}

/* Dark theme specific styles */
@media (prefers-color-scheme: dark) {
    .stream-event {
        background: rgba(33, 150, 243, 0.15);
        border: 1px solid rgba(33, 150, 243, 0.4);
    }
    .stream-event small {
        color: rgba(255, 255, 255, 0.6);
    }
    .ai-response {
        background: rgba(156, 39, 176, 0.15);
        border: 1px solid rgba(156, 39, 176, 0.4);
    }
}
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'stream_events' not in st.session_state:
    st.session_state.stream_events = []
if 'user_profile' not in st.session_state:
    st.session_state.user_profile = {}
if 'ai_recommendations' not in st.session_state:
    st.session_state.ai_recommendations = ""
if 'conversation_history' not in st.session_state:
    st.session_state.conversation_history = {}
if 'current_question' not in st.session_state:
    st.session_state.current_question = ""
if 'question_type' not in st.session_state:
    st.session_state.question_type = ""
if 'immediate_answer' not in st.session_state:
    st.session_state.immediate_answer = ""
if 'use_real_llm' not in st.session_state:
    st.session_state.use_real_llm = False

# Main UI
st.title("⚡ DynamoDB Real-time Streams + AI Demo (Enhanced)")
st.markdown("**Experience how DynamoDB Streams feed real-time data to AI for dynamic personalization**")

# LLM Mode Selection
st.markdown("---")
col_mode1, col_mode2 = st.columns(2)

with col_mode1:
    llm_mode = st.radio(
        "🤖 AI Response Mode:",
        ["🎭 Simulated Responses (Fast)", "☁️ Real AWS Bedrock LLM (Slow)"],
        index=0 if not st.session_state.use_real_llm else 1,
        horizontal=False
    )
    st.session_state.use_real_llm = llm_mode.startswith("☁️")

with col_mode2:
    if st.session_state.use_real_llm:
        st.success("✅ Using Real AWS Bedrock Claude")
        st.info("💡 Requires AWS credentials")
    else:
        st.info("🎭 Using Simulated AI Responses")
        st.success("⚡ Fast demo mode - no AWS needed")

st.markdown("---")

# Sidebar for architecture steps
with st.sidebar:
    st.markdown("### 🏗️ Architecture Steps")
    
    st.markdown("""
    <div style="background: rgba(0, 123, 255, 0.1); padding: 12px; border-radius: 8px; border-left: 4px solid #007bff; margin: 8px 0; font-family: 'Courier New', monospace; font-size: 12px;">
        <strong>1. User Action</strong><br>
        👤 User clicks behavior button<br>
        📊 Action triggers in UI
    </div>
    
    <div style="background: rgba(40, 167, 69, 0.1); padding: 12px; border-radius: 8px; border-left: 4px solid #28a745; margin: 8px 0; font-family: 'Courier New', monospace; font-size: 12px;">
        <strong>2. DynamoDB Write</strong><br>
        💾 Data inserted to table<br>
        ⚡ Change captured instantly
    </div>
    
    <div style="background: rgba(255, 193, 7, 0.1); padding: 12px; border-radius: 8px; border-left: 4px solid #ffc107; margin: 8px 0; font-family: 'Courier New', monospace; font-size: 12px;">
        <strong>3. Stream Event</strong><br>
        🔄 DynamoDB Stream triggers<br>
        📡 Event sent to processor
    </div>
    
    <div style="background: rgba(220, 53, 69, 0.1); padding: 12px; border-radius: 8px; border-left: 4px solid #dc3545; margin: 8px 0; font-family: 'Courier New', monospace; font-size: 12px;">
        <strong>4. Data Processing</strong><br>
        🧮 Aggregate user behavior<br>
        📈 Update preferences/scores
    </div>
    
    <div style="background: rgba(111, 66, 193, 0.1); padding: 12px; border-radius: 8px; border-left: 4px solid #6f42c1; margin: 8px 0; font-family: 'Courier New', monospace; font-size: 12px;">
        <strong>5. AI Context Build</strong><br>
        🤖 Create dynamic prompt<br>
        📝 Include real-time data
    </div>
    
    <div style="background: rgba(23, 162, 184, 0.1); padding: 12px; border-radius: 8px; border-left: 4px solid #17a2b8; margin: 8px 0; font-family: 'Courier New', monospace; font-size: 12px;">
        <strong>6. LLM Call</strong><br>
        ☁️ Send to AWS Bedrock<br>
        🧠 Claude processes context
    </div>
    
    <div style="background: rgba(108, 117, 125, 0.1); padding: 12px; border-radius: 8px; border-left: 4px solid #6c757d; margin: 8px 0; font-family: 'Courier New', monospace; font-size: 12px;">
        <strong>7. AI Response</strong><br>
        💬 Personalized recommendations<br>
        🎯 Based on real-time behavior
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("---")
    st.markdown("**⏱️ Total Latency: <100ms**")
    st.markdown("**🔄 Updates: Real-time**")

# Create layout
col1, col2 = st.columns([1, 1])

with col1:
    st.header("🔄 Real-time Stream Events")
    
    # User selection
    user_id = st.selectbox("Select User:", USER_LIST)
    
    # Show user's historical data
    if user_id in FAKE_HISTORY:
        history = FAKE_HISTORY[user_id]
        
        with st.expander(f"📚 {user_id.replace('_', ' ').title()}'s Historical Data"):
            hist_col1, hist_col2 = st.columns(2)
            
            with hist_col1:
                st.markdown("**Past Conversations:**")
                if history['conversations']:
                    for conv in history['conversations']:
                        st.markdown(f"• {conv['date']}: *{conv['query']}*")
                else:
                    st.markdown("*No previous conversations*")
            
            with hist_col2:
                st.markdown("**Past Behaviors:**")
                if history['past_behaviors']:
                    for behavior in history['past_behaviors']:
                        st.markdown(f"• {behavior['date']}: {behavior['behavior']} - {behavior['product']}")
                else:
                    st.markdown("*No previous behaviors*")
    
    # Behavior simulation buttons
    st.subheader("Simulate User Behavior")
    
    behavior_cols = st.columns(3)
    
    with behavior_cols[0]:
        if st.button("👀 View Product", use_container_width=True):
            event = simulate_stream_event(user_id, 'view_product')
            st.session_state.stream_events.append(event)
        
        if st.button("🛒 Add to Cart", use_container_width=True):
            event = simulate_stream_event(user_id, 'add_to_cart')
            st.session_state.stream_events.append(event)
    
    with behavior_cols[1]:
        if st.button("💳 Purchase", use_container_width=True):
            event = simulate_stream_event(user_id, 'purchase')
            st.session_state.stream_events.append(event)
        
        if st.button("🔍 Search", use_container_width=True):
            event = simulate_stream_event(user_id, 'search')
            st.session_state.stream_events.append(event)
    
    with behavior_cols[2]:
        if st.button("❤️ Add to Wishlist", use_container_width=True):
            event = simulate_stream_event(user_id, 'wishlist')
            st.session_state.stream_events.append(event)
        
        if st.button("⭐ Write Review", use_container_width=True):
            event = simulate_stream_event(user_id, 'review')
            st.session_state.stream_events.append(event)
    
    # Auto-generate events
    if st.button("🎲 Generate Random Activity", use_container_width=True):
        for _ in range(3):
            behavior = random.choice(list(USER_BEHAVIORS.keys()))
            event = simulate_stream_event(user_id, behavior)
            st.session_state.stream_events.append(event)
    
    # User questions section
    st.subheader("💬 Ask Questions")
    
    # Combined question interface
    all_questions = {
        "Product Questions": [
            "What products do you recommend for me?",
            "Show me items similar to what I've been looking at",
            "What's trending in my favorite categories?",
            "Suggest products within my budget",
            "What would complement my recent purchases?"
        ],
        "General Questions": [
            "What is your return policy?",
            "How long does shipping usually take?",
            "Do you offer customer support?",
            "What payment methods do you accept?",
            "How do I track my order?",
            "Do you have a loyalty program?"
        ]
    }
    
    # Flatten all questions for selection
    question_options = []
    for category, questions in all_questions.items():
        for q in questions:
            question_options.append(q)
    
    # Add custom option
    question_options.append("Ask your own question...")
    
    selected_question = st.selectbox("Choose or create a question:", question_options)
    
    # Handle custom question input
    if selected_question == "Ask your own question...":
        custom_question = st.text_input("✏️ Enter your question:")
        final_question = custom_question
    else:
        final_question = selected_question
    
    if st.button("❓ Ask Question", use_container_width=True) and final_question:
        st.session_state.current_question = final_question
        
        # Determine if it's product-related or general
        product_keywords = ['recommend', 'suggest', 'show', 'find', 'product', 'item', 'buy', 'purchase', 'similar', 'what should i', 'help me', 'trending', 'budget', 'complement']
        if any(keyword in final_question.lower() for keyword in product_keywords):
            st.session_state.question_type = "product"
        else:
            st.session_state.question_type = "general"
        
        # Generate immediate LLM response
        spinner_text = "AI generating response..." if st.session_state.use_real_llm else "Generating simulated response..."
        with st.spinner(spinner_text):
            immediate_response = generate_ai_response(
                final_question, 
                st.session_state.question_type,
                use_real_llm=st.session_state.use_real_llm
            )
            st.session_state.immediate_answer = immediate_response
        
        # Create a question event in the stream
        question_event = {
            'eventName': 'INSERT',
            'eventSource': 'aws:dynamodb',
            'eventVersion': '1.1',
            'dynamodb': {
                'Keys': {
                    'user_id': {'S': user_id},
                    'timestamp': {'S': datetime.now().isoformat()}
                },
                'NewImage': {
                    'user_id': {'S': user_id},
                    'timestamp': {'S': datetime.now().isoformat()},
                    'behavior_type': {'S': 'question'},
                    'question_text': {'S': final_question},
                    'question_type': {'S': st.session_state.question_type},
                    'weight': {'N': '4'},  # Higher weight for custom questions
                    'session_id': {'S': f"session_{random.randint(1000, 9999)}"}
                }
            }
        }
        st.session_state.stream_events.append(question_event)
        
        # Show immediate response
        st.success(f"✅ Question added to stream and answered!")
    
    # Clear events
    if st.button("🗑️ Clear All Data", use_container_width=True):
        st.session_state.stream_events = []
        st.session_state.user_profile = {}
        st.session_state.ai_recommendations = ""
        st.session_state.current_question = ""
        st.session_state.question_type = ""
        st.session_state.immediate_answer = ""
    
    # Display recent stream events
    st.subheader("📊 Recent Stream Events")
    st.markdown("🎯 **Demo Goal**: Shows real-time data capture flowing to AI for personalization")
    
    # Show last 5 events with demo context
    recent_events = st.session_state.stream_events[-5:]
    if recent_events:
        for i, event in enumerate(reversed(recent_events)):
            if 'dynamodb' in event:
                data = event['dynamodb']['NewImage']
                behavior = data.get('behavior_type', {}).get('S', '')
                timestamp = data.get('timestamp', {}).get('S', '')
                
                if behavior == 'question':
                    question_text = data.get('question_text', {}).get('S', '')
                    question_type = data.get('question_type', {}).get('S', '')
                    
                    st.markdown(f"""
                    <div class="stream-event" style="border-left-color: #17a2b8;">
                        <strong>❓ Asked Question</strong> ({question_type}): {question_text}<br>
                        <small>⏰ {timestamp[:19]} | 🔄 Captured in DynamoDB Stream → AI Context</small>
                    </div>
                    """, unsafe_allow_html=True)
                else:
                    product_id = data.get('product_id', {}).get('S', '')
                    product_name = next((p['name'] for p in SAMPLE_PRODUCTS if p['id'] == product_id), product_id)
                    
                    st.markdown(f"""
                    <div class="stream-event">
                        <strong>{USER_BEHAVIORS[behavior]['description']}</strong>: {product_name}<br>
                        <small>⏰ {timestamp[:19]} | 🔄 Captured in DynamoDB Stream → AI Context</small>
                    </div>
                    """, unsafe_allow_html=True)
    else:
        st.info("📊 No stream events yet. Start interacting to see real-time data capture!")

with col2:
    st.header("🤖 AI Processing & Recommendations")
    
    # Process events for AI if we have any
    if st.session_state.stream_events:
        # Filter events for current user
        user_events = [e for e in st.session_state.stream_events 
                      if e.get('dynamodb', {}).get('NewImage', {}).get('user_id', {}).get('S') == user_id]
        
        if user_events:
            # Process stream data
            st.session_state.user_profile = process_stream_for_ai(user_events)
            
            # Display real-time metrics
            st.subheader("📈 Real-time User Profile")
            
            metrics_col1, metrics_col2, metrics_col3 = st.columns(3)
            
            with metrics_col1:
                st.metric("Total Interactions", st.session_state.user_profile['total_interactions'])
            
            with metrics_col2:
                st.metric("Engagement Score", st.session_state.user_profile['engagement_score'])
            
            with metrics_col3:
                top_category = st.session_state.user_profile['top_categories'][0][0] if st.session_state.user_profile['top_categories'] else "None"
                st.metric("Top Category", top_category)
            
            # Show category preferences
            if st.session_state.user_profile['top_categories']:
                st.subheader("🎯 Category Preferences (Real-time)")
                for category, score in st.session_state.user_profile['top_categories']:
                    st.progress(min(score / 20, 1.0), text=f"{category.title()}: {score}")
            
            # Show recent behavior
            if st.session_state.user_profile['behavior_patterns']:
                st.subheader("📊 Behavior Patterns")
                for behavior, count in st.session_state.user_profile['behavior_patterns'].items():
                    st.write(f"• {USER_BEHAVIORS[behavior]['description']}: {count}x")
            
            # Data filtering options
            st.subheader("🔍 Configure Data Sent to LLM")
            
            # Historical data options
            hist_col1, hist_col2 = st.columns(2)
            
            with hist_col1:
                st.markdown("**Historical Data:**")
                include_history = st.checkbox("Include Past Purchase History", value=False)
                include_conversations = st.checkbox("Include Previous Conversations", value=False)
            
            with hist_col2:
                st.markdown("**Session Data:**")
                include_interactions = st.checkbox("Include Total Interactions", value=True)
                include_engagement = st.checkbox("Include Engagement Score", value=True)
            
            filter_col1, filter_col2 = st.columns(2)
            
            with filter_col1:
                include_categories = st.checkbox("Include Category Preferences", value=True)
                include_recent_products = st.checkbox("Include Recent Products", value=True)
            
            with filter_col2:
                include_behavior_patterns = st.checkbox("Include Behavior Patterns", value=True)
            
            # Generate filtered user profile
            filtered_profile = st.session_state.user_profile.copy()
            if not include_interactions:
                filtered_profile.pop('total_interactions', None)
            if not include_engagement:
                filtered_profile.pop('engagement_score', None)
            if not include_categories:
                filtered_profile.pop('top_categories', None)
                filtered_profile.pop('category_preferences', None)
            if not include_recent_products:
                filtered_profile.pop('recent_products', None)
            if not include_behavior_patterns:
                filtered_profile.pop('behavior_patterns', None)
            
            # Show data summary sent to LLM
            st.subheader("📊 Data Summary Sent to LLM")
            
            with st.expander("📝 View LLM Input Data", expanded=True):
                st.json(filtered_profile)
            
            # Generate AI recommendations with comparison
            comparison_mode = st.radio(
                "Choose Analysis Mode:",
                ["🔄 Compare Data Combinations", "🎯 Single Analysis"],
                horizontal=True
            )
            
            if comparison_mode == "🔄 Compare Data Combinations":
                if st.button("🧠 Generate 3-Way Comparison", use_container_width=True):
                    spinner_text = "AI analyzing different data combinations..." if st.session_state.use_real_llm else "Generating simulated comparisons..."
                    with st.spinner(spinner_text):
                        # Generate with session data only
                        session_only = generate_ai_recommendations(filtered_profile, user_id, False, False, st.session_state.use_real_llm)
                        # Generate with session + history
                        session_plus_history = generate_ai_recommendations(filtered_profile, user_id, True, False, st.session_state.use_real_llm)
                        # Generate with session + history + conversations
                        full_context = generate_ai_recommendations(filtered_profile, user_id, True, True, st.session_state.use_real_llm)
                        
                        # Store all for display
                        st.session_state.session_only = session_only
                        st.session_state.session_plus_history = session_plus_history
                        st.session_state.full_context = full_context
                
                # Display 3-way comparison
                if hasattr(st.session_state, 'session_only') and hasattr(st.session_state, 'session_plus_history') and hasattr(st.session_state, 'full_context'):
                    st.subheader("🔄 AI Response Comparison: Data Impact")
                    
                    comp_col1, comp_col2, comp_col3 = st.columns(3)
                    
                    with comp_col1:
                        st.markdown("**🔵 Session Data Only**")
                        st.markdown(f"""
                        <div class="ai-response" style="border-left-color: #dc3545; font-size: 12px;">
                            {st.session_state.session_only}
                        </div>
                        """, unsafe_allow_html=True)
                    
                    with comp_col2:
                        st.markdown("**🟡 + Purchase History**")
                        st.markdown(f"""
                        <div class="ai-response" style="border-left-color: #ffc107; font-size: 12px;">
                            {st.session_state.session_plus_history}
                        </div>
                        """, unsafe_allow_html=True)
                    
                    with comp_col3:
                        st.markdown("**🟢 + Conversation History**")
                        st.markdown(f"""
                        <div class="ai-response" style="border-left-color: #28a745; font-size: 12px;">
                            {st.session_state.full_context}
                        </div>
                        """, unsafe_allow_html=True)
                    
                    # Analysis of differences
                    st.markdown("---")
                    st.subheader("📊 Data Richness Impact Analysis")
                    
                    impact_col1, impact_col2, impact_col3 = st.columns(3)
                    
                    with impact_col1:
                        st.markdown("**🔵 Session Only:**")
                        st.info("ℹ️ Real-time behavior only")
                        st.warning("⚠️ No historical context")
                        st.warning("⚠️ Limited personalization")
                    
                    with impact_col2:
                        st.markdown("**🟡 + Purchase History:**")
                        st.success("✓ Past purchase patterns")
                        st.success("✓ Category preferences")
                        st.warning("⚠️ No conversation context")
                    
                    with impact_col3:
                        st.markdown("**🟢 + Conversations:**")
                        st.success("✓ Complete user journey")
                        st.success("✓ Intent understanding")
                        st.success("✓ Maximum personalization")
            
            else:
                # Single analysis mode
                if st.button("🧠 Generate AI Recommendations", use_container_width=True):
                    spinner_text = "AI analyzing real-time data..." if st.session_state.use_real_llm else "Generating simulated recommendations..."
                    with st.spinner(spinner_text):
                        st.session_state.ai_recommendations = generate_ai_recommendations(
                            filtered_profile, user_id, include_history, include_conversations, st.session_state.use_real_llm
                        )
                
                # Display single AI recommendations
                if st.session_state.ai_recommendations:
                    st.subheader("🎯 AI Recommendations")
                    st.markdown(f"""
                    <div class="ai-response">
                        {st.session_state.ai_recommendations}
                    </div>
                    """, unsafe_allow_html=True)
            
            # Handle user questions
            if 'current_question' in st.session_state and st.session_state.current_question:
                st.markdown("---")
                st.subheader(f"❓ Question: {st.session_state.current_question}")
                
                # Show immediate answer if available
                if 'immediate_answer' in st.session_state:
                    st.markdown("**🤖 Immediate AI Response:**")
                    st.markdown(f"""
                    <div class="ai-response">
                        {st.session_state.immediate_answer}
                    </div>
                    """, unsafe_allow_html=True)
                
                question_type = st.session_state.question_type
                
                if question_type == "product":
                    st.info("📊 **Product Question**: Using DynamoDB data for personalized response")
                    
                    # Show comparison for product questions
                    if st.button("🔄 Compare: With vs Without Data", use_container_width=True):
                        spinner_text = "Generating responses with and without DynamoDB data..." if st.session_state.use_real_llm else "Generating simulated comparisons..."
                        with st.spinner(spinner_text):
                            # With DynamoDB data
                            with_data = generate_ai_response(
                                st.session_state.current_question, 
                                "product", 
                                filtered_profile, 
                                user_id, 
                                include_history, 
                                include_conversations,
                                st.session_state.use_real_llm
                            )
                            
                            # Without DynamoDB data (pure LLM)
                            without_data = generate_ai_response(
                                st.session_state.current_question, 
                                "general",
                                use_real_llm=st.session_state.use_real_llm
                            )
                            
                            # Display comparison
                            resp_col1, resp_col2 = st.columns(2)
                            
                            with resp_col1:
                                st.markdown("**🟢 With DynamoDB Context**")
                                st.markdown(f"""
                                <div class="ai-response" style="border-left-color: #28a745;">
                                    {with_data}
                                </div>
                                """, unsafe_allow_html=True)
                                st.success("✓ Personalized based on user data")
                                st.success("✓ Context-aware recommendations")
                            
                            with resp_col2:
                                st.markdown("**🔴 Pure LLM Response**")
                                st.markdown(f"""
                                <div class="ai-response" style="border-left-color: #dc3545;">
                                    {without_data}
                                </div>
                                """, unsafe_allow_html=True)
                                st.warning("⚠️ Generic, non-personalized")
                                st.warning("⚠️ No user context")
                
                else:
                    st.info("💬 **General Question**: Pure LLM response (no user data needed)")
                    
                    if st.button("🤖 Get Answer", use_container_width=True):
                        spinner_text = "AI generating response..." if st.session_state.use_real_llm else "Generating simulated response..."
                        with st.spinner(spinner_text):
                            response = generate_ai_response(
                                st.session_state.current_question, 
                                "general",
                                use_real_llm=st.session_state.use_real_llm
            )
                            
                            st.markdown("**🤖 AI Response**")
                            st.markdown(f"""
                            <div class="ai-response">
                                {response}
                            </div>
                            """, unsafe_allow_html=True)
                            
                            st.info("💡 **Note**: This response doesn't use any user-specific data from DynamoDB")
                
                # Always provide option for comprehensive response
                st.markdown("---")
                st.subheader("🎆 Comprehensive Response Options")
                
                comp_option_col1, comp_option_col2 = st.columns(2)
                
                with comp_option_col1:
                    if st.button("📊 Answer + Recommendations", use_container_width=True):
                        spinner_text = "Generating comprehensive response..." if st.session_state.use_real_llm else "Generating simulated comprehensive response..."
                        with st.spinner(spinner_text):
                            # Get the direct answer
                            direct_answer = generate_ai_response(
                                st.session_state.current_question, 
                                st.session_state.question_type if st.session_state.question_type == "general" else "general",
                                use_real_llm=st.session_state.use_real_llm
                            )
                            
                            # Get personalized recommendations
                            recommendations = generate_ai_response(
                                "Based on this conversation, what products would you recommend?", 
                                "product", 
                                filtered_profile, 
                                user_id, 
                                include_history, 
                                include_conversations,
                                st.session_state.use_real_llm
                            )
                            
                            st.markdown("**💬 Direct Answer:**")
                            st.markdown(f"""
                            <div class="ai-response" style="border-left-color: #17a2b8;">
                                {direct_answer}
                            </div>
                            """, unsafe_allow_html=True)
                            
                            st.markdown("**🛍️ Personalized Recommendations:**")
                            st.markdown(f"""
                            <div class="ai-response" style="border-left-color: #28a745;">
                                {recommendations}
                            </div>
                            """, unsafe_allow_html=True)
                            
                            st.success("✓ Combined: Direct answer + DynamoDB-enhanced recommendations")
                
                with comp_option_col2:
                    if st.button("🧠 Context-Aware Response", use_container_width=True):
                        spinner_text = "Generating context-aware response..." if st.session_state.use_real_llm else "Generating simulated context-aware response..."
                        with st.spinner(spinner_text):
                            # Create a comprehensive prompt that includes the question and user context
                            context_prompt = f"""
                            User Question: '{st.session_state.current_question}'
                            
                            You are a shopping assistant. Answer the user's question and then provide personalized recommendations based on their profile.
                            
                            User Context:
                            """
                            
                            if user_profile:
                                if 'total_interactions' in user_profile:
                                    context_prompt += f"\n- Total Interactions: {user_profile['total_interactions']}"
                                if 'top_categories' in user_profile:
                                    context_prompt += f"\n- Preferred Categories: {[cat for cat, score in user_profile['top_categories']]}"
                                if 'recent_products' in user_profile:
                                    context_prompt += f"\n- Recent Products: {user_profile['recent_products'][-3:]}"
                            
                            if user_id and include_history and user_id in FAKE_HISTORY:
                                history = FAKE_HISTORY[user_id]
                                if history['past_behaviors']:
                                    context_prompt += f"\n\nPast Purchases:"
                                    for behavior in history['past_behaviors'][-3:]:
                                        context_prompt += f"\n- {behavior['product']} ({behavior['category']})"
                            
                            context_prompt += "\n\nProvide a helpful answer to their question, then suggest relevant products based on their profile."
                            
                            context_response = call_llm(context_prompt, st.session_state.use_real_llm, user_profile)
                            
                            st.markdown("**🧠 Context-Aware Response:**")
                            st.markdown(f"""
                            <div class="ai-response" style="border-left-color: #6f42c1;">
                                {context_response}
                            </div>
                            """, unsafe_allow_html=True)
                            
                            st.success("✓ Blended: Question answer + user context + recommendations")
    
    else:
        st.info("👆 Start simulating user behavior to see real-time AI processing!")

# Bottom section - Architecture explanation
st.markdown("---")
st.markdown('<h2 style="font-family: \'Georgia\', serif; font-size: 2rem; color: #2c3e50; text-align: center; margin-bottom: 2rem;">🏗️ DynamoDB Streams Architecture</h2>', unsafe_allow_html=True)

arch_col1, arch_col2, arch_col3 = st.columns(3)

with arch_col1:
    st.markdown("""
    <div style="font-family: 'Trebuchet MS', sans-serif; background: rgba(52, 152, 219, 0.1); padding: 20px; border-radius: 10px; border-left: 5px solid #3498db;">
        <h3 style="font-family: 'Trebuchet MS', sans-serif; color: #3498db; margin-bottom: 15px;">📊 Data Capture</h3>
        <ul style="font-family: 'Trebuchet MS', sans-serif; font-size: 14px; line-height: 1.6;">
            <li><strong>DynamoDB Streams</strong> capture all changes</li>
            <li><strong>Real-time events</strong> trigger immediately</li>
            <li><strong>Ordered sequence</strong> maintains consistency</li>
            <li><strong>24-hour retention</strong> for processing</li>
        </ul>
    </div>
    """, unsafe_allow_html=True)

with arch_col2:
    st.markdown("""
    <div style="font-family: 'Trebuchet MS', sans-serif; background: rgba(241, 196, 15, 0.1); padding: 20px; border-radius: 10px; border-left: 5px solid #f1c40f;">
        <h3 style="font-family: 'Trebuchet MS', sans-serif; color: #f39c12; margin-bottom: 15px;">⚡ Stream Processing</h3>
        <ul style="font-family: 'Trebuchet MS', sans-serif; font-size: 14px; line-height: 1.6;">
            <li><strong>Lambda triggers</strong> process events</li>
            <li><strong>Batch processing</strong> for efficiency</li>
            <li><strong>Real-time aggregation</strong> of user behavior</li>
            <li><strong>Context building</strong> for AI</li>
        </ul>
    </div>
    """, unsafe_allow_html=True)

with arch_col3:
    st.markdown("""
    <div style="font-family: 'Trebuchet MS', sans-serif; background: rgba(155, 89, 182, 0.1); padding: 20px; border-radius: 10px; border-left: 5px solid #9b59b6;">
        <h3 style="font-family: 'Trebuchet MS', sans-serif; color: #9b59b6; margin-bottom: 15px;">🤖 AI Enhancement</h3>
        <ul style="font-family: 'Trebuchet MS', sans-serif; font-size: 14px; line-height: 1.6;">
            <li><strong>Dynamic prompts</strong> from stream data</li>
            <li><strong>Personalization</strong> updates instantly</li>
            <li><strong>Behavior-driven</strong> recommendations</li>
            <li><strong>Context-aware</strong> responses</li>
        </ul>
    </div>
    """, unsafe_allow_html=True)

st.info("💡 **Key Insight**: DynamoDB Streams enable real-time AI personalization by instantly capturing user behavior and feeding it to AI models for dynamic recommendations!")