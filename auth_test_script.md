# Authentication Flow Test Script

## 1. Signup Test
1. Navigate to `/signup`
2. Enter test credentials:
   - Email: `test_auth@example.com`
   - Password: `TestAuth123!`
   - Full Name: `Auth Test User`
   - Organization: `Test Org`
3. Submit form
4. Verify:
   - Success message appears
   - Redirected to login page
   - Check browser console for errors
   - Check network tab for signup request/response

## 2. Login Test
1. Navigate to `/login`
2. Enter credentials from signup
3. Submit form
4. Verify:
   - Successful login
   - Redirect to dashboard
   - Check JWT tokens in cookies
   - Check network tab for:
     - CORS headers
     - Response status
     - Response body

## 3. Backend Logs Check
1. View backend logs for auth endpoint
2. Check for:
   - CORS configuration
   - Request processing
   - Error messages

## 4. Expected Issues Checklist
- [ ] CORS configuration
- [ ] Response headers
- [ ] Token generation
- [ ] Frontend token handling
