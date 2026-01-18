# DeliveryAI - Deployment Guide

Quick guide to deploy DeliveryAI platform for online demo.

## 🚀 Recommended: Railway.app (Easiest)

### Why Railway?
- ✅ Free tier available ($5 credit/month)
- ✅ Auto-deploys from GitHub
- ✅ Built-in PostgreSQL database
- ✅ Simple configuration
- ✅ Automatic HTTPS

### Step-by-Step Deployment

#### 1. Prepare Repository

```bash
cd c:/Users/Onass/Documents/DeliveryAI

# Initialize git if not already done
git init
git add .
git commit -m "Initial commit - DeliveryAI platform"

# Create GitHub repository and push
git remote add origin https://github.com/YOUR_USERNAME/deliveryai.git
git branch -M main
git push -u origin main
```

#### 2. Deploy Backend on Railway

1. **Go to [Railway.app](https://railway.app)** and sign up with GitHub

2. **Create New Project** → "Deploy from GitHub repo"

3. **Select your repository**

4. **Add PostgreSQL Database:**
   - Click "New" → "Database" → "PostgreSQL"
   - Railway will create a database and provide connection string

5. **Configure Backend Service:**
   - Click "New" → "GitHub Repo" → Select your repo
   - Set root directory: `backend`
   - Add environment variables:
     ```
     DATABASE_URL=${{Postgres.DATABASE_URL}}
     SECRET_KEY=your-generated-secret-key-here
     REDIS_HOST=redis
     REDIS_PORT=6379
     CORS_ORIGINS=["https://your-frontend-url.up.railway.app"]
     ```

6. **Add Redis:**
   - Click "New" → "Database" → "Redis"

7. **Deploy!** Railway will automatically build and deploy

#### 3. Deploy Frontend on Railway

1. **Add another service:**
   - Click "New" → "GitHub Repo" → Select same repo
   - Set root directory: `frontend`

2. **Set environment variables:**
   ```
   VITE_API_URL=https://your-backend-url.up.railway.app
   ```

3. **Deploy!**

#### 4. Seed the Database

After backend deploys, run seed command:

```bash
# Install Railway CLI
npm i -g @railway/cli

# Login
railway login

# Link to project
railway link

# Run seed command
railway run python -m app.seed_data
```

---

## Alternative: Render.com

### Backend Deployment (render.yaml)

Already configured in [render.yaml](file:///c:/Users/Onass/Documents/DeliveryAI/render.yaml)

1. **Go to [Render.com](https://render.com)**
2. **New** → "Blueprint"
3. **Connect your GitHub repo**
4. **Apply** - Render will create all services automatically

### Manual Setup on Render

If not using blueprint:

1. **Create PostgreSQL Database:**
   - New → PostgreSQL
   - Name: deliveryai-db
   - Copy internal database URL

2. **Create Redis:**
   - New → Redis
   - Name: deliveryai-redis

3. **Create Web Service (Backend):**
   - New → Web Service
   - Connect GitHub repo
   - Root directory: `backend`
   - Build command: `pip install -r requirements.txt`
   - Start command: `alembic upgrade head && uvicorn app.main:app --host 0.0.0.0 --port $PORT`
   - Add environment variables

4. **Create Web Service (Frontend):**
   - New → Static Site
   - Root directory: `frontend`
   - Build command: `npm install && npm run build`
   - Publish directory: `dist`

---

## Alternative: Vercel (Frontend) + Railway (Backend)

### Backend on Railway
Follow Railway backend steps above

### Frontend on Vercel

1. **Install Vercel CLI:**
   ```bash
   npm i -g vercel
   ```

2. **Deploy:**
   ```bash
   cd frontend
   vercel --prod
   ```

3. **Set environment variable:**
   - In Vercel dashboard, add `VITE_API_URL`

---

## Alternative: Heroku

### Backend

```bash
# Login to Heroku
heroku login

# Create app
heroku create deliveryai-backend

# Add PostgreSQL
heroku addons:create heroku-postgresql:mini

# Add Redis
heroku addons:create heroku-redis:mini

# Set environment variables
heroku config:set SECRET_KEY=your-secret-key

# Deploy
cd backend
git init
heroku git:remote -a deliveryai-backend
git add .
git commit -m "Deploy backend"
git push heroku main
```

### Frontend

```bash
heroku create deliveryai-frontend

# Set buildpack
heroku buildpacks:set heroku/nodejs

cd frontend
git init
heroku git:remote -a deliveryai-frontend
git add .
git commit -m "Deploy frontend"
git push heroku main
```

---

## Post-Deployment Steps

### 1. Seed Database

```bash
# Railway
railway run python -m app.seed_data

# Render
# Use Render Shell from dashboard

# Heroku
heroku run python -m app.seed_data -a deliveryai-backend
```

### 2. Update CORS Origins

Update backend environment variable:
```
CORS_ORIGINS=["https://your-frontend-url.com"]
```

### 3. Test the Deployment

1. Visit frontend URL
2. Click "Create Delivery"
3. Test route suggestion: Lagos → Accra
4. Create a delivery and verify tracking

---

## Environment Variables Reference

### Backend (.env)

```env
DATABASE_URL=postgresql://user:pass@host:5432/db
SECRET_KEY=your-secret-key-min-32-chars
REDIS_HOST=redis-host
REDIS_PORT=6379
CORS_ORIGINS=["https://your-frontend.com"]
DEBUG=false
```

### Frontend (.env)

```env
VITE_API_URL=https://your-backend-api.com
```

---

## Cost Estimates

### Free Tier Options

**Railway:**
- $5 credit/month (enough for demo)
- ~500 hours of usage

**Render:**
- Free PostgreSQL (90 days, then $7/month)
- Free Redis (25MB)
- Free Web Service (sleeps after inactivity)

**Vercel:**
- Free for frontend (hobby tier)

**Heroku:**
- No longer offers free tier
- Minimum $5/month per dyno

---

## Monitoring & Maintenance

### Health Checks

Backend exposes health endpoint:
```
GET https://your-backend.com/health
```

### View Logs

**Railway:**
```bash
railway logs
```

**Render:**
- View in dashboard

**Heroku:**
```bash
heroku logs --tail -a app-name
```

---

## Troubleshooting

### Database Connection Issues

1. Check DATABASE_URL format
2. Verify database is running
3. Check network/firewall rules

### CORS Errors

1. Update CORS_ORIGINS in backend
2. Ensure frontend URL is exact match
3. Redeploy backend

### Build Failures

**Backend:**
- Check Python version (3.11+)
- Verify all dependencies in requirements.txt

**Frontend:**
- Check Node version (18+)
- Clear node_modules and reinstall

---

## Production Checklist

Before going to production:

- [ ] Change SECRET_KEY to secure random value
- [ ] Set DEBUG=false
- [ ] Configure custom domain
- [ ] Set up SSL/HTTPS
- [ ] Enable database backups
- [ ] Set up monitoring (Sentry, etc.)
- [ ] Configure rate limiting
- [ ] Review security headers
- [ ] Set up CI/CD pipeline
- [ ] Create admin user
- [ ] Document backup/restore procedures

---

## Demo Credentials

After seeding database:

**Merchant Account:**
- Email: merchant@deliveryai.com
- Password: password123

**⚠️ IMPORTANT:** Change default password in production!

---

## Need Help?

- Railway Discord: https://discord.gg/railway
- Render Community: https://community.render.com
- GitHub Issues: Create issue in your repository
