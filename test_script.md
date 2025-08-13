# MartechEngine Comprehensive Test Script

This script provides a step-by-step process to test all core features of the MartechEngine application. Follow each step carefully and document any issues found.

## Prerequisites
- MartechEngine application is running (frontend, backend, PostgreSQL, Redis)
- Browser with developer tools enabled

## 1. Authentication Flow Testing

### 1.1 User Registration
- [ ] Navigate to `/signup`
- [ ] Test form validation:
  - [ ] Submit empty form (should show validation errors)
  - [ ] Enter invalid email format (should show validation error)
  - [ ] Enter password less than 8 characters (should show validation error)
  - [ ] Enter password without uppercase (should show validation error)
  - [ ] Enter password without lowercase (should show validation error)
  - [ ] Enter password without number (should show validation error)
  - [ ] Enter password without special character (should show validation error)
- [ ] Complete form with valid data:
  - Email: `test_user@example.com`
  - Password: `Test@123456`
  - Full Name: `Test User`
  - Organization Name: `Test Organization`
- [ ] Submit form
- [ ] Verify success message appears
- [ ] Verify redirection to login page

### 1.2 User Login
- [ ] Navigate to `/login`
- [ ] Test form validation:
  - [ ] Submit empty form (should show validation errors)
  - [ ] Enter invalid email format (should show validation error)
  - [ ] Enter incorrect credentials (should show error message)
- [ ] Enter valid credentials:
  - Email: `test_user@example.com`
  - Password: `Test@123456`
- [ ] Submit form
- [ ] Verify successful login
- [ ] Verify redirection to dashboard
- [ ] Check browser console for any errors
- [ ] Check network tab for any failed requests
- [ ] Verify JWT tokens are stored in cookies

### 1.3 Authentication Persistence
- [ ] Refresh the page
- [ ] Verify user remains logged in
- [ ] Verify dashboard content loads correctly

### 1.4 Logout
- [ ] Click logout button in navigation
- [ ] Verify redirection to login page
- [ ] Try to access dashboard (should redirect to login)
- [ ] Verify JWT tokens are removed from cookies

## 2. Dashboard & Project Management Testing

### 2.1 Dashboard UI
- [ ] Login again
- [ ] Verify dashboard loads correctly
- [ ] Verify project list component renders
- [ ] Verify create project button is visible
- [ ] Check responsive behavior (resize browser window)
- [ ] Verify loading states work correctly

### 2.2 Project Creation
- [ ] Click "Create Project" button
- [ ] Test form validation:
  - [ ] Submit empty form (should show validation errors)
  - [ ] Enter invalid URL format (should show validation error)
- [ ] Complete form with valid data:
  - Name: `Test Project`
  - URL: `https://example.com`
- [ ] Submit form
- [ ] Verify project appears in project list
- [ ] Verify success notification appears

### 2.3 Project List
- [ ] Verify project list shows all projects
- [ ] Verify project cards display correct information
- [ ] Verify project status indicators work correctly
- [ ] Test sorting/filtering if implemented

### 2.4 Project Update
- [ ] Click on project card to edit
- [ ] Modify project details
- [ ] Save changes
- [ ] Verify changes are reflected in project list
- [ ] Verify success notification appears

### 2.5 Project Deletion
- [ ] Find delete button/option for a project
- [ ] Trigger deletion
- [ ] Verify confirmation dialog appears
- [ ] Confirm deletion
- [ ] Verify project is removed from list
- [ ] Verify success notification appears

## 3. User Profile Management Testing

### 3.1 Profile View
- [ ] Navigate to account settings page
- [ ] Verify current user information is displayed
- [ ] Verify form fields are pre-populated with current data

### 3.2 Profile Update
- [ ] Modify full name field
- [ ] Submit form
- [ ] Verify success notification appears
- [ ] Verify changes are reflected in UI
- [ ] Refresh page and verify changes persist

### 3.3 Password Change
- [ ] Navigate to password change form
- [ ] Test form validation:
  - [ ] Submit empty form (should show validation errors)
  - [ ] Enter incorrect current password (should show error)
  - [ ] Enter new password that doesn't meet requirements (should show validation errors)
  - [ ] Enter confirmation that doesn't match new password (should show validation error)
- [ ] Complete form with valid data:
  - Current Password: `Test@123456`
  - New Password: `NewTest@123456`
  - Confirm Password: `NewTest@123456`
- [ ] Submit form
- [ ] Verify success notification appears
- [ ] Logout and login with new password
- [ ] Verify successful login with new password

## 4. Error Handling & Edge Cases

### 4.1 Network Error Handling
- [ ] Temporarily disable network connection
- [ ] Attempt various operations (login, project creation, etc.)
- [ ] Verify appropriate error messages are displayed
- [ ] Re-enable network connection
- [ ] Verify application recovers gracefully

### 4.2 Session Expiration
- [ ] Manually expire/remove JWT token from cookies
- [ ] Attempt to access protected routes
- [ ] Verify redirection to login page
- [ ] Verify appropriate message is displayed

### 4.3 Form Input Edge Cases
- [ ] Test very long inputs in text fields
- [ ] Test special characters in input fields
- [ ] Test copy-paste functionality in forms
- [ ] Test form submission with keyboard (Enter key)

## 5. Performance & UI Testing

### 5.1 Loading States
- [ ] Verify loading indicators appear during API calls
- [ ] Verify skeleton loaders work correctly
- [ ] Check for any UI flickering during state transitions

### 5.2 Responsive Design
- [ ] Test application on different viewport sizes
- [ ] Verify mobile navigation works correctly
- [ ] Check for any overflow issues or horizontal scrolling
- [ ] Verify all interactive elements are accessible on mobile

### 5.3 Browser Compatibility
- [ ] Test application in different browsers if possible
- [ ] Verify consistent behavior across browsers

## Test Results

### Bugs Found
1. 
2. 
3. 

### Performance Issues
1. 
2. 
3. 

### UI/UX Issues
1. 
2. 
3. 

## Conclusion
- Overall stability assessment:
- Critical issues to address:
- Recommendations for improvement:
