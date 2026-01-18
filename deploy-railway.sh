#!/bin/bash

# Quick deployment script for Railway

echo "🚀 DeliveryAI - Railway Deployment Script"
echo "=========================================="

# Check if git is initialized
if [ ! -d .git ]; then
    echo "📦 Initializing git repository..."
    git init
    git add .
    git commit -m "Initial commit - DeliveryAI platform"
fi

# Check if Railway CLI is installed
if ! command -v railway &> /dev/null; then
    echo "❌ Railway CLI not found!"
    echo "📥 Install it with: npm i -g @railway/cli"
    exit 1
fi

echo "🔐 Logging into Railway..."
railway login

echo "📋 Creating new Railway project..."
railway init

echo "⚙️  Setting up services..."
echo ""
echo "Please complete these steps in the Railway dashboard:"
echo "1. Add PostgreSQL database"
echo "2. Add Redis database"
echo "3. Create backend service (root: backend)"
echo "4. Create frontend service (root: frontend)"
echo ""
echo "Press Enter when ready to continue..."
read

echo "🔧 Linking project..."
railway link

echo "🌱 Seeding database..."
railway run python -m app.seed_data

echo ""
echo "✅ Deployment configuration complete!"
echo ""
echo "🌐 Your services will be available at:"
echo "   Backend:  https://[project-name]-backend.up.railway.app"
echo "   Frontend: https://[project-name]-frontend.up.railway.app"
echo ""
echo "📝 Don't forget to:"
echo "   1. Update CORS_ORIGINS in backend with frontend URL"
echo "   2. Update VITE_API_URL in frontend with backend URL"
echo "   3. Redeploy both services"
echo ""
echo "🎉 Happy deploying!"
