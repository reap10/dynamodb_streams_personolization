# 🚀 DynamoDB Real-time Streams + AI Demo (Enhanced)

> **Enhanced version with both simulated and real LLM options for flexible demonstration**

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://python.org)
[![AWS](https://img.shields.io/badge/AWS-DynamoDB%20Streams%20%7C%20Bedrock-orange.svg)](https://aws.amazon.com)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.28+-red.svg)](https://streamlit.io)

## 🆕 What's New in Enhanced Version

### 🎭 Dual AI Response Modes
- **🎭 Simulated Mode**: Fast demo responses without AWS credentials
- **☁️ Real LLM Mode**: Actual AWS Bedrock Claude integration

### ⚡ Key Benefits
- **No AWS Setup Required** for basic demo
- **Instant Responses** in simulated mode
- **Full AWS Integration** when credentials available
- **Same Functionality** in both modes

## 🚀 Quick Start

### Method 1: Fast Demo (No AWS Required)
```bash
cd demo-dynamodb-realtime-streams-enhanced
pip3 install -r requirements.txt
streamlit run realtime_streams_demo.py
```
**✅ Works immediately - no setup needed!**

### Method 2: Full AWS Integration
```bash
# Configure AWS credentials first
aws configure

# Then run demo
cd demo-dynamodb-realtime-streams-enhanced
pip3 install -r requirements.txt
streamlit run realtime_streams_demo.py
```

## 🎮 How to Use

1. **Choose AI Mode**: Select between Simulated or Real LLM at the top
2. **Select User**: Pick from dropdown
3. **Simulate Behavior**: Click action buttons (View, Purchase, etc.)
4. **Ask Questions**: Use predefined or custom questions
5. **Generate AI Responses**: See personalized recommendations

## 🔄 Mode Comparison

| Feature | 🎭 Simulated Mode | ☁️ Real LLM Mode |
|---------|------------------|------------------|
| **Speed** | ⚡ Instant | 🐌 2-3 seconds |
| **Setup** | ✅ None required | 🔧 AWS credentials |
| **Cost** | 💰 Free | 💸 AWS charges |
| **Responses** | 🎯 Context-aware simulation | 🧠 Real AI intelligence |
| **Demo Value** | 📊 Perfect for presentations | 🚀 Full production experience |

## 🎯 Demo Scenarios

### Scenario 1: Quick Presentation
- Use **🎭 Simulated Mode**
- Show real-time data capture
- Demonstrate personalization concepts
- No technical setup required

### Scenario 2: Technical Deep Dive
- Use **☁️ Real LLM Mode**
- Show actual AWS Bedrock integration
- Compare response quality
- Demonstrate production readiness

## 🏗️ Architecture

Same powerful DynamoDB Streams architecture with enhanced flexibility:

```
User Action → Stream Event → Profile Update → AI Mode Selection → Response
     ⚡           ⚡              ⚡              🎭/☁️           📝
   instant     instant        instant      simulated/real    output
```

## 💡 Key Insights

- **Real-time Data Capture**: Instant behavior tracking
- **Dynamic Personalization**: Context-aware responses
- **Flexible Deployment**: Demo or production ready
- **Cost Optimization**: Choose mode based on needs

## 🔧 Technical Features

- **Dual Response Engine**: Simulated + Real LLM
- **Context-Aware Simulation**: Uses user profile data
- **Seamless Mode Switching**: No restart required
- **Full Feature Parity**: Same functionality in both modes

---

**⭐ Perfect for demos, presentations, and production deployment!**