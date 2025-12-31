# Deployment Guide

## Frontend Deployment (Vercel)

### Prerequisites
- GitHub account
- Vercel account (free tier available)
- Push your code to GitHub

### Steps

1. **Push Code to GitHub**
   ```powershell
   git init
   git add .
   git commit -m "Initial commit"
   git remote add origin your-repo-url
   git push -u origin main
   ```

2. **Deploy to Vercel**
   - Go to [vercel.com](https://vercel.com)
   - Click "New Project"
   - Import your GitHub repository
   - Select the `frontend` folder as the root directory
   - Add environment variables:
     - `NEXT_PUBLIC_API_URL`: Your backend URL (e.g., `https://your-backend.railway.app`)
     - `NEXT_PUBLIC_OPENAI_API_KEY`: Your OpenAI API key
   - Click "Deploy"

3. **Configure Custom Domain (Optional)**
   - Go to Project Settings > Domains
   - Add your custom domain
   - Update DNS records as instructed

Your frontend will be live at `https://your-project.vercel.app`

## Backend Deployment (Render/Railway)

### Option 1: Deploy to Render

1. **Create Render Account**
   - Go to [render.com](https://render.com)
   - Sign up for free tier

2. **Create New Web Service**
   - Click "New" > "Web Service"
   - Connect your GitHub repository
   - Configure:
     - **Name**: cogniassess-api
     - **Root Directory**: `backend`
     - **Build Command**: `pip install -r requirements.txt`
     - **Start Command**: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
     - **Environment**: Python 3

3. **Add Environment Variables**
   - `OPENAI_API_KEY`: Your OpenAI API key
   - `CORS_ORIGINS`: Your Vercel frontend URL
   - `UPLOAD_DIR`: `./uploads`

4. **Deploy**
   - Click "Create Web Service"
   - Render will build and deploy automatically

Your backend API will be live at `https://your-service.onrender.com`

### Option 2: Deploy to Railway

1. **Create Railway Account**
   - Go to [railway.app](https://railway.app)
   - Sign up with GitHub

2. **Deploy from GitHub**
   - Click "New Project"
   - Select "Deploy from GitHub repo"
   - Choose your repository
   - Railway auto-detects Python project

3. **Configure Service**
   - Set root directory to `backend` if needed
   - Add environment variables:
     - `OPENAI_API_KEY`
     - `CORS_ORIGINS`
     - `UPLOAD_DIR`

4. **Generate Domain**
   - Go to Settings > Generate Domain
   - Copy the provided URL

Your backend API will be live at `https://your-service.railway.app`

## Post-Deployment Configuration

### 1. Update Frontend Environment

Update your Vercel deployment with the backend URL:
- Go to Vercel Project Settings > Environment Variables
- Update `NEXT_PUBLIC_API_URL` with your deployed backend URL
- Redeploy the frontend

### 2. Update Backend CORS

Update your backend environment variable:
- `CORS_ORIGINS`: Add your Vercel frontend URL

### 3. Test the Integration

1. Visit your frontend URL
2. Start an assessment
3. Check browser console and network tab for errors
4. Verify backend API is responding

## Environment Variables Summary

### Frontend (Vercel)
```
NEXT_PUBLIC_API_URL=https://your-backend-url
NEXT_PUBLIC_OPENAI_API_KEY=sk-...
```

### Backend (Render/Railway)
```
OPENAI_API_KEY=sk-...
CORS_ORIGINS=https://your-frontend-url
UPLOAD_DIR=./uploads
MAX_FILE_SIZE=104857600
```

## Monitoring and Logs

### Vercel
- View deployment logs in Vercel dashboard
- Monitor function invocations and errors
- Set up error tracking with Sentry (optional)

### Render/Railway
- View application logs in real-time
- Monitor resource usage
- Set up health check endpoints

## Scaling Considerations

### Free Tier Limits

**Vercel Free Tier:**
- 100 GB bandwidth/month
- Unlimited builds
- Automatic HTTPS

**Render Free Tier:**
- 750 hours/month
- Apps sleep after 15 minutes of inactivity
- 512 MB RAM

**Railway Free Tier:**
- $5 credit/month
- Automatic scaling
- 1 GB RAM

### Upgrade Recommendations

Consider upgrading when:
- More than 10,000 monthly assessments
- Need for persistent storage (database)
- Require faster cold start times
- Need more compute resources

## Troubleshooting

### Frontend Issues

**Build Fails:**
- Check Node.js version compatibility
- Verify all dependencies are in package.json
- Check for TypeScript errors

**API Connection Errors:**
- Verify NEXT_PUBLIC_API_URL is correct
- Check CORS configuration in backend
- Ensure backend is deployed and running

### Backend Issues

**Deployment Fails:**
- Check Python version (3.10+)
- Verify requirements.txt is complete
- Check for syntax errors in code

**API Errors:**
- Check environment variables are set
- Verify OpenAI API key is valid
- Monitor backend logs for errors

**File Upload Issues:**
- Ensure UPLOAD_DIR has write permissions
- Check file size limits
- Verify multipart/form-data handling

## Security Best Practices

1. **API Keys**
   - Never commit API keys to Git
   - Use environment variables
   - Rotate keys regularly

2. **CORS Configuration**
   - Restrict to specific origins
   - Don't use wildcard (*) in production

3. **File Uploads**
   - Implement file size limits
   - Validate file types
   - Scan for malware (in production)

4. **Rate Limiting**
   - Implement rate limiting on API endpoints
   - Use Vercel's built-in protection

## Cost Optimization

1. **Frontend**
   - Use Next.js Image optimization
   - Enable caching headers
   - Minimize bundle size

2. **Backend**
   - Implement request caching
   - Optimize model loading
   - Use serverless functions for light workloads

3. **OpenAI API**
   - Use gpt-4o-mini for cost efficiency
   - Implement response caching
   - Set reasonable token limits

## Support and Resources

- [Next.js Documentation](https://nextjs.org/docs)
- [FastAPI Documentation](https://fastapi.tiangolo.com)
- [Vercel Documentation](https://vercel.com/docs)
- [Render Documentation](https://render.com/docs)
- [Railway Documentation](https://docs.railway.app)
