# DeliveryAI - Quick Deploy Guide

Choose your preferred platform and follow the steps:

## 🚀 Option 1: Railway (Recommended for Full Stack)

**Fastest deployment with database included**

### Prerequisites
```bash
npm install -g @railway/cli
```

### Quick Start

**Windows:**
```bash
cd c:\Users\Onass\Documents\DeliveryAI
.\deploy-railway.bat
```

**Mac/Linux:**
```bash
cd c:/Users/Onass/Documents/DeliveryAI
chmod +x deploy-railway.sh
./deploy-railway.sh
```

### Manual Steps

1. **Push to GitHub:**
   ```bash
   git init
   git add .
   git commit -m "Initial commit"
   git remote add origin https://github.com/YOUR_USERNAME/deliveryai.git
   git push -u origin main
   ```

2. **Go to [railway.app](https://railway.app)**
   - Sign up with GitHub
   - Create new project from GitHub repo

3. **Add Services:**
   - Add PostgreSQL (New → Database → PostgreSQL)
   - Add Redis (New → Database → Redis)

4. **Deploy Backend:**
   - New → Deploy from repo
   - Root directory: `backend`
   - Environment variables:
     ```
     DATABASE_URL=${{Postgres.DATABASE_URL}}
     REDIS_HOST=${{Redis.REDIS_HOST}}
     REDIS_PORT=${{Redis.REDIS_PORT}}
     SECRET_KEY=your-secret-key-minimum-32-characters
     ```

5. **Deploy Frontend:**
   - New → Deploy from repo (same repo)
   - Root directory: `frontend`
   - Environment variable:
     ```
     VITE_API_URL=https://your-backend.railway.app
     ```

6. **Seed Database:**
   ```bash
   railway link
   railway run python -m app.seed_data
   ```

**Done!** Your app is live at:
- Frontend: `https://[project-name]-frontend.up.railway.app`
- Backend: `https://[project-name]-backend.up.railway.app`

---

## 🎨 Option 2: Vercel (Frontend) + Railway (Backend)

**Best for easy frontend deployment**

### Backend on Railway
Follow Railway backend steps above

### Frontend on Vercel

```bash
cd frontend
npm install -g vercel
vercel login
vercel --prod
```

In Vercel dashboard, add environment variable:
- `VITE_API_URL` = Your Railway backend URL

---

## 🔧 Option 3: Render (Blueprint Deployment)

**One-click deployment**

1. **Push to GitHub** (see Railway step 1)

2. **Go to [render.com](https://render.com)**

3. **New → Blueprint**

4. **Connect your GitHub repo**

5. **Deploy!** 
   - Render will automatically create:
     - PostgreSQL database
     - Redis instance
     - Backend web service
     - Frontend static site

6. **Seed database** using Render shell in dashboard

---

## ⚙️ Post-Deployment Configuration

### Update Backend CORS

In your backend environment variables:
```
CORS_ORIGINS=["https://your-frontend-url.com"]
```

### Seed the Database

**Railway:**
```bash
railway run python -m app.seed_data
```

**Render:**
Use Shell from dashboard:
```bash
python -m app.seed_data
```

### Test Your Deployment

1. Visit your frontend URL
2. Try Language switcher (EN/FR)
3. Create a delivery: Lagos → Accra
4. Verify tracking works

---

## 🔐 Demo Credentials

After seeding:
- Email: `merchant@deliveryai.com`
- Password: `password123`

⚠️ **Change in production!**

---

## 📊 Platform Comparison

| Platform | Free Tier | Database | Ease | Best For |
|----------|-----------|----------|------|----------|
| Railway | $5/month credit | ✅ PostgreSQL + Redis | ⭐⭐⭐⭐⭐ | Full stack demo |
| Render | Free (sleeps) | ✅ PostgreSQL (90 days) | ⭐⭐⭐⭐ | Production-ready |
| Vercel + Railway | Generous | Via Railway | ⭐⭐⭐⭐ | Fast frontend |
| Heroku | No free tier | ✅ Paid only | ⭐⭐⭐ | Enterprise |

---

## 🐛 Common Issues

### CORS Error
- Update `CORS_ORIGINS` in backend with exact frontend URL
- Redeploy backend

### Database Connection Failed
- Verify `DATABASE_URL` environment variable
- Check database is running

### Build Failed
- Ensure Python 3.11+ for backend
- Ensure Node 18+ for frontend

---

## 📚 Full Documentation

See [DEPLOYMENT.md](file:///c:/Users/Onass/Documents/DeliveryAI/docs/DEPLOYMENT.md) for detailed instructions.

---

## 🆘 Need Help?

1. Check [DEPLOYMENT.md](file:///c:/Users/Onass/Documents/DeliveryAI/docs/DEPLOYMENT.md) for troubleshooting
2. Railway Discord: https://discord.gg/railway
3. Render Community: https://community.render.com

---

**Next:** Share your demo URL and start testing! 🎉
