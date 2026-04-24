# AI Resume Analyzer - Frontend

A modern, professional React-based frontend for the AI Resume Analyzer application. This frontend provides an intuitive interface for users to upload resumes and receive AI-powered analysis.

## ✨ Features

- **🤖 AI-Powered Analysis**: Advanced NLP-based resume evaluation
- **📊 Detailed Reports**: Comprehensive visualizations with multiple chart types
- **🎯 Job-Level Specific Analysis**: Role-specific resume evaluation
- **💨 Instant Results**: Analyze resume in seconds
- **📱 Responsive Design**: Works seamlessly on desktop, tablet, and mobile
- **🔐 Secure Authentication**: JWT-based user authentication
- **💡 Smart Suggestions**: AI-generated actionable improvements
- **📚 History Tracking**: View all your past analyses
- **📈 Admin Dashboard**: Analytics and system monitoring

## 🚀 Quick Start

### Prerequisites

- Node.js 16+ and npm 8+
- Running backend API (see backend README)

### Installation

1. **Clone the repository**
   ```bash
   cd ai-resume-analyzer/frontend
   ```

2. **Install dependencies**
   ```bash
   npm install
   ```

3. **Configure environment**
   ```bash
   cp .env.example .env
   # Edit .env and set VITE_API_URL to your backend API
   ```

4. **Start development server**
   ```bash
   npm run dev
   ```

The application will open at `http://localhost:5173`

## 📁 Project Structure

```
src/
├── api/                    # API integration layer
│   ├── adminApi.js        # Admin endpoints
│   ├── analysisApi.js     # Analysis endpoints
│   ├── authApi.js         # Authentication endpoints
│   └── resumeApi.js       # Resume endpoints
├── components/            # Reusable components
│   ├── admin/            # Admin components
│   ├── analysis/         # Analysis display components
│   ├── auth/             # Authentication components
│   ├── common/           # Common components
│   ├── charts/           # Chart components
│   ├── job/              # Job related components
│   ├── layout/           # Layout components
│   └── upload/           # Upload components
├── context/              # React Context for state management
│   └── AuthContext.jsx   # Authentication context
├── hooks/                # Custom React hooks
├── pages/                # Page components
│   ├── admin/
│   ├── AnalyzerPage.jsx
│   ├── HistoryPage.jsx
│   ├── HomePage.jsx
│   ├── LoginPage.jsx
│   ├── RegisterPage.jsx
│   ├── ResumeUploadPage.jsx
│   └── ResultPage.jsx
├── router/               # Routing configuration
│   ├── routes.jsx
│   ├── ProtectedRoute.jsx
│   └── AdminRoute.jsx
├── styles/              # Global styles
├── utils/               # Utility functions
├── App.jsx              # Root component
└── main.jsx             # Entry point
```

## 🎨 Pages Overview

### HomePage
- Landing page with feature overview
- Call-to-action buttons
- Feature highlights
- How-it-works section

### LoginPage
- Email/password authentication
- Input validation
- Error handling
- Link to registration

### RegisterPage
- User registration form
- Password confirmation
- Form validation
- Link to login

### ResumeUploadPage
- **Drag-and-drop** file upload
- Analysis mode selection (Normal/Job-Level)
- Job level picker (7 levels: Internship to Manager)
- File validation (PDF, DOCX max 25MB)
- Loading state with spinner
- Error/success notifications

### ResultPage
- **Multiple tabs**: Overview, Breakdown, Skills, Suggestions
- **Score visualization**: 
  - Circular grade display (A+, A, B+, etc.)
  - Radar chart for multi-dimensional analysis
  - Bar charts for score breakdown
  - Pie charts for skill distribution
- Match score with percentage and grade
- Selection probability
- ATS optimization score
- Semantic match score
- Missing skills list
- AI-generated improvement suggestions
- Copy results to clipboard
- Navigation buttons

### HistoryPage
- Resume analysis history table
- Search functionality
- Mode filtering (Normal/Job-Level)
- Pagination (10 items per page)
- Score visualization with color coding
- View past results button

### AdminDashboard
- System analytics
- Total users, resumes, analyses
- Average match score
- Mode distribution pie chart
- Score distribution bar chart
- Recent activity table (top 10)
- Real-time statistics

## 🔧 Configuration

### Environment Variables

Create a `.env` file in the frontend directory:

```env
# Backend API URL
VITE_API_URL=http://localhost:8000/api
```

For production, update this to your deployed backend URL.

## 📦 Build

### Development
```bash
npm run dev
```

### Production Build
```bash
npm run build
```

Build output will be in the `dist/` directory.

### Preview Production Build
```bash
npm run preview
```

## 🎨 Styling

The frontend uses:
- **Tailwind CSS**: Utility-first CSS framework
- **Custom CSS**: Global styles in `src/styles/`
- **Gradient backgrounds**: Modern visual design
- **Responsive design**: Mobile-first approach

## 📊 Charts and Visualizations

Charts are built with **Recharts**:
- **RadarChart**: Multi-dimensional score analysis
- **BarChart**: Score breakdowns
- **PieChart**: Skills distribution
- **LineChart**: Historical trends (extensible)

## 🔐 Authentication

The frontend implements JWT-based authentication:

1. User registers/logs in
2. Backend returns JWT access token
3. Token stored in localStorage
4. Token sent in Authorization header for API requests
5. Protected routes check for valid token

### AuthContext

Access authentication state anywhere:

```jsx
import { useAuth } from '../context/AuthContext';

const MyComponent = () => {
  const { user, token, handleLogin, handleLogout } = useAuth();
  
  if (!token) return <Navigate to="/login" />;
  
  return <div>Welcome {user?.email}</div>;
};
```

## 🛡️ Protected Routes

Routes are protected using `<ProtectedRoute>` component:

```jsx
<ProtectedRoute>
  <ResumeUploadPage />
</ProtectedRoute>
```

Unauthenticated users are automatically redirected to login.

## 💾 Data Flow

1. **Upload Resume**: User selects file and analysis mode
2. **API Call**: Frontend sends file to backend
3. **Processing**: Backend analyzes resume
4. **Results**: Frontend receives analysis data
5. **Display**: ResultPage shows comprehensive results
6. **Save**: Results stored in localStorage and backend
7. **History**: User can view past analyses

## 🚀 Performance

- **Code splitting**: Lazy loading of pages
- **Image optimization**: Optimized assets
- **Caching**: LocalStorage for session data
- **API integration**: Efficient error handling

## 🐛 Troubleshooting

### API Connection Issues

If you see "Cannot reach API" errors:

1. Check backend is running on `http://localhost:8000`
2. Verify `.env` file has correct `VITE_API_URL`
3. Check CORS headers in backend configuration
4. Restart development server: `npm run dev`

### Authentication Issues

- Clear localStorage: `localStorage.clear()`
- Check if token is present: `localStorage.getItem('access_token')`
- Verify backend authentication endpoint

### Upload Issues

- Check file size (max 25MB)
- Verify file format (PDF, DOCX only)
- Check backend `/uploads` directory permissions

## 📚 Dependencies

Key packages used:

```json
{
  "react": "^18.0+",
  "react-router-dom": "^6.0+",
  "axios": "^1.0+",
  "recharts": "^2.0+",
  "tailwindcss": "^3.0+",
  "vite": "^4.0+"
}
```

See `package.json` for full dependency list.

## 🤝 Integration with Backend

This frontend is designed to work with the AI Resume Analyzer backend.

**Backend Repository**: See parent directory `backend/`

**API Documentation**: See `BACKEND_API_DOCUMENTATION.md` in backend

Key endpoints:

- `POST /api/auth/register` - User registration
- `POST /api/auth/login` - User login
- `POST /api/analysis/run` - Resume analysis
- `GET /api/admin/stats` - Admin statistics
- `GET /api/admin/history` - Resume history

## 📖 Usage Guide

### For Users

1. **Register** on the HomePage
2. **Login** with your credentials
3. **Upload Resume**:
   - Drag-drop or click to select file
   - Choose analysis mode (Normal or Job-Level)
   - Select job level if applicable
   - Click "Analyze"
4. **View Results**:
   - Check match score and grade
   - Review score breakdown
   - See missing skills
   - Read improvement suggestions
5. **Check History**: View all past analyses

### For Admins

1. Login with admin account
2. Navigate to Dashboard
3. View system statistics
4. Monitor user activity
5. Analyze resume patterns

## 🎯 Best Practices

1. **Always validate** user input before API calls
2. **Handle errors** gracefully with user-friendly messages
3. **Store tokens** securely in localStorage
4. **Use AuthContext** for global auth state
5. **Implement lazy loading** for better performance
6. **Use responsive classes** for mobile compatibility

## 📝 Hindi Language Support

The frontend includes Hindi language support in:

- Labels and instructions
- Error and success messages
- Placeholder text
- Page titles

Messages use Hindi transliteration for better readability.

## 🔄 State Management

- **AuthContext**: Global authentication state
- **useState**: Component-level state
- **localStorage**: Persistent data storage
- **useEffect**: Side effects and data fetching

For complex state, consider Redux or Zustand in future.

## 📱 Responsive Breakpoints

- Mobile: < 640px
- Tablet: 640px - 1024px
- Desktop: > 1024px

## 🎭 Component Customization

All components are built with Tailwind CSS classes for easy customization.

Colors:
- Primary: Blue (from-blue-600 to-blue-700)
- Secondary: Purple (from-purple-600 to-purple-700)
- Success: Green (#10b981)
- Warning: Yellow (#f59e0b)
- Error: Red (#ef4444)

## 📚 Additional Resources

- [React Documentation](https://react.dev)
- [Tailwind CSS Docs](https://tailwindcss.com)
- [React Router Docs](https://reactrouter.com)
- [Recharts Documentation](https://recharts.org)
- [Vite Documentation](https://vitejs.dev)

## 📄 License

This project is part of the AI Resume Analyzer system.

## 🤝 Support

For issues or questions:
1. Check the troubleshooting section
2. Review backend logs
3. Check browser console for errors
4. Verify API connection

---

**Happy Analyzing! 🚀**
