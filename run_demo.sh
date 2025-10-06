#!/bin/bash

echo "🚀 DynamoDB Real-time Streams + AI Demo (Enhanced)"
echo "=================================================="
echo ""
echo "🆕 Enhanced with dual AI modes:"
echo "   🎭 Simulated Mode: Fast demo (no AWS needed)"
echo "   ☁️ Real LLM Mode: AWS Bedrock integration"
echo ""
echo "Installing requirements..."
pip3 install -r requirements.txt

echo ""
echo "Starting Enhanced Demo..."
echo "📊 Choose your AI mode in the interface!"
echo ""

streamlit run realtime_streams_demo.py