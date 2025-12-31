# 🔧 Troubleshooting Guide

## Common Issues and Solutions

### Frontend Issues

#### 1. Dependencies Installation Fails

**Error**: `npm install` fails or shows errors

**Solutions**:
```powershell
# Clear npm cache
npm cache clean --force

# Delete node_modules and package-lock.json
Remove-Item -Recurse -Force node_modules
Remove-Item package-lock.json

# Reinstall
npm install

# If still fails, try with legacy peer deps
npm install --legacy-peer-deps
```

#### 2. Camera/Microphone Not Accessible

**Error**: "Permission denied" or devices not showing

**Solutions**:
- **Chrome**: Click lock icon in address bar → Site settings → Camera/Microphone → Allow
- **Edge**: Settings → Site permissions → Camera/Microphone → Add exception
- **Firefox**: Click shield icon → Permissions → Allow Camera/Microphone
- Make sure you're on `localhost` or `https://` (required by browsers)
- Close other applications using camera/microphone
- Restart browser after changing permissions

#### 3. Speech Recognition Not Working

**Error**: No transcription appearing, or "Speech recognition not supported"

**Solutions**:
- Only works in **Chrome** and **Edge** browsers
- Not supported in Firefox, Safari (use Chrome/Edge instead)
- Ensure microphone permissions are granted
- Check browser console for errors
- Test microphone in browser settings

**Alternative**: For production, implement server-side speech recognition:
```typescript
// Use OpenAI Whisper API instead
const formData = new FormData()
formData.append('file', audioBlob)
const response = await fetch('https://api.openai.com/v1/audio/transcriptions', {
  method: 'POST',
  headers: { 'Authorization': `Bearer ${API_KEY}` },
  body: formData
})
```

#### 4. TypeScript Errors

**Error**: Type errors in IDE or build

**Solutions**:
```powershell
# Ensure all dependencies are installed
npm install

# Clear Next.js cache
Remove-Item -Recurse -Force .next

# Rebuild
npm run build

# If type issues persist, add to tsconfig.json:
# "skipLibCheck": true
```

#### 5. Tailwind Styles Not Working

**Error**: Classes not applying, styling looks broken

**Solutions**:
```powershell
# Restart development server
npm run dev

# Clear Next.js cache
Remove-Item -Recurse -Force .next

# Ensure postcss.config.js exists
# Ensure tailwind.config.ts has correct content paths
```

#### 6. API Connection Errors

**Error**: "Failed to fetch", CORS errors, 404 on API calls

**Solutions**:
- Verify backend is running on port 8000
- Check `NEXT_PUBLIC_API_URL` in `.env.local` is correct
- Ensure backend CORS_ORIGINS includes `http://localhost:3000`
- Check browser console for exact error
- Test backend directly: http://localhost:8000/health

### Backend Issues

#### 1. Python Dependencies Installation Fails

**Error**: `pip install` fails

**Solutions**:
```powershell
# Ensure virtual environment is activated
.\venv\Scripts\Activate.ps1

# Upgrade pip
python -m pip install --upgrade pip

# Install wheel first
pip install wheel

# Try installing requirements again
pip install -r requirements.txt

# If specific package fails (e.g., librosa), install separately:
pip install librosa==0.10.1
```

#### 2. librosa Installation Issues

**Error**: "Failed building wheel for librosa" or numpy errors

**Solutions**:
```powershell
# Install build tools
pip install wheel setuptools

# Install numpy first
pip install numpy==1.26.3

# Then install librosa
pip install librosa==0.10.1

# On Windows, may need Visual C++ Build Tools
# Download from: https://visualstudio.microsoft.com/visual-cpp-build-tools/
```

#### 3. DeepFace/OpenCV Issues

**Error**: "No module named 'cv2'" or DeepFace import errors

**Solutions**:
```powershell
# Reinstall opencv
pip uninstall opencv-python opencv-python-headless
pip install opencv-python==4.9.0.80

# If DeepFace has issues
pip install --upgrade deepface

# May need system dependencies (Windows usually fine)
```

#### 4. OpenAI API Errors

**Error**: "Invalid API key", "Rate limit exceeded", "Insufficient quota"

**Solutions**:
- Verify API key in `.env` is correct (starts with `sk-`)
- Check API key has not expired
- Verify billing is set up: https://platform.openai.com/account/billing
- Check usage limits: https://platform.openai.com/account/usage
- For rate limits, implement retry logic or wait before retrying

#### 5. File Upload Issues

**Error**: "File too large", upload fails, or files not saving

**Solutions**:
```powershell
# Check uploads directory exists and is writable
New-Item -ItemType Directory -Force -Path uploads/audio
New-Item -ItemType Directory -Force -Path uploads/video

# Increase file size limit in .env
MAX_FILE_SIZE=104857600  # 100MB

# Check disk space
# Verify file permissions on uploads directory
```

#### 6. Port Already in Use

**Error**: "Address already in use" on port 8000

**Solutions**:
```powershell
# Find process using port 8000
netstat -ano | findstr :8000

# Kill the process (replace PID with actual process ID)
taskkill /PID <PID> /F

# Or use a different port
uvicorn app.main:app --port 8001
```

### Integration Issues

#### 1. CORS Errors

**Error**: "CORS policy" errors in browser console

**Solutions**:

Backend `.env`:
```
CORS_ORIGINS=http://localhost:3000,http://127.0.0.1:3000
```

If still failing, check `app/main.py`:
```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

#### 2. WebSocket Errors

**Error**: WebSocket connection failed

**Solutions**:
- Next.js uses WebSocket for hot reload
- Usually not critical, but if persistent:
```powershell
# Clear .next directory
Remove-Item -Recurse -Force .next

# Restart dev server
npm run dev
```

#### 3. Video Processing Slow

**Error**: Video analysis takes too long

**Solutions**:

In `backend/app/services/video_analyzer.py`:
```python
# Increase frame sampling interval (analyze fewer frames)
sample_interval = 60  # Analyze every 60 frames instead of 30

# Use faster detector
DeepFace.analyze(
    frame,
    actions=['emotion'],
    enforce_detection=False,
    detector_backend='opencv'  # Fastest option
)
```

### Build/Deployment Issues

#### 1. Next.js Build Fails

**Error**: Build errors during `npm run build`

**Solutions**:
```powershell
# Clear cache and rebuild
Remove-Item -Recurse -Force .next
npm run build

# Check for any TypeScript errors
npm run build 2>&1 | Select-String "error"

# Verify all environment variables are set
```

#### 2. Vercel Deployment Fails

**Error**: Deployment fails on Vercel

**Solutions**:
- Check build logs in Vercel dashboard
- Ensure all environment variables are set in Vercel
- Verify `vercel.json` configuration
- Check if package.json scripts are correct
- Ensure Next.js version is compatible

#### 3. Backend Deployment Fails (Render/Railway)

**Error**: Backend deployment fails

**Solutions**:
- Check that `requirements.txt` is complete
- Verify Python version (3.10+)
- Ensure start command is correct: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
- Check environment variables are set
- Review deployment logs for specific errors

### Performance Issues

#### 1. Slow Analysis

**Issue**: Analysis takes very long

**Solutions**:
- Reduce video frame sampling
- Use smaller audio chunks
- Implement background task processing
- Cache repeated analyses
- Use faster GPT model (gpt-3.5-turbo)

#### 2. High Memory Usage

**Issue**: Application uses too much memory

**Solutions**:
- Reduce video resolution before processing
- Process files in chunks
- Clear temporary files after processing
- Implement file cleanup job
- Monitor and limit concurrent analyses

#### 3. Large Bundle Size (Frontend)

**Issue**: Frontend bundle too large

**Solutions**:
```javascript
// next.config.js
module.exports = {
  experimental: {
    optimizePackageImports: ['lucide-react', 'recharts']
  }
}

// Use dynamic imports for heavy components
const VideoPreview = dynamic(() => import('@/components/VideoPreview'), {
  ssr: false
})
```

## Debugging Tips

### Frontend Debugging

1. **Enable Verbose Logging**
```typescript
console.log('Recording state:', { isRecording, transcript })
```

2. **Check Network Tab**
- Open DevTools → Network tab
- Look for failed API calls
- Check request/response payloads

3. **Check Console Errors**
- Open DevTools → Console tab
- Look for error messages
- Check for warnings

### Backend Debugging

1. **Enable Debug Mode**
```python
# app/main.py
if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True, log_level="debug")
```

2. **Add Logging**
```python
import logging
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

logger.debug(f"Processing file: {audio_path}")
```

3. **Test Endpoints Directly**
```powershell
# Test health endpoint
curl http://localhost:8000/health

# Test with Postman or use FastAPI docs
# http://localhost:8000/docs
```

## Getting Help

### Information to Include

When asking for help, include:
1. **Error message** (full text)
2. **Steps to reproduce** the issue
3. **Environment**:
   - OS (Windows/Mac/Linux)
   - Node.js version (`node --version`)
   - Python version (`python --version`)
   - Browser (Chrome/Edge/Firefox)
4. **What you've tried** already
5. **Relevant logs** from console/terminal

### Useful Commands

```powershell
# Check versions
node --version
npm --version
python --version
pip --version

# Check running processes
Get-Process | Where-Object {$_.ProcessName -match "node|python"}

# Check ports in use
netstat -ano | findstr :3000
netstat -ano | findstr :8000

# View recent logs (Windows PowerShell)
Get-Content -Tail 50 -Wait backend/logs/app.log
```

### Resources

- **Next.js Issues**: https://github.com/vercel/next.js/issues
- **FastAPI Issues**: https://github.com/tiangolo/fastapi/issues
- **Stack Overflow**: Tag questions with `nextjs`, `fastapi`, `python`
- **Project Documentation**: Check README files in frontend/ and backend/

## Prevention Tips

1. **Keep Dependencies Updated**
```powershell
# Frontend
npm outdated
npm update

# Backend
pip list --outdated
pip install --upgrade package-name
```

2. **Use Version Control**
```powershell
git init
git add .
git commit -m "Working version"
# Commit before major changes
```

3. **Test Incrementally**
- Test each feature as you build
- Don't make multiple changes at once
- Keep backup of working version

4. **Monitor Resources**
- Check disk space regularly
- Monitor memory usage
- Clear temporary files

5. **Regular Maintenance**
- Clear browser cache periodically
- Restart development servers
- Clean build artifacts
- Update API keys if needed

---

**Still stuck?** Review the specific README files:
- `frontend/README.md` for frontend issues
- `backend/README.md` for backend issues
- `DEPLOYMENT.md` for deployment issues
- `QUICKSTART.md` for setup issues
