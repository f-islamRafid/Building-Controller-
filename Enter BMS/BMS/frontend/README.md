# Building Management System - React Frontend

A modern React frontend for the Building Management System (BMS) application.

## Features

- **User Authentication**: Login and registration with JWT tokens
- **Resident Dashboard**:
  - View profile and apartment information
  - Submit maintenance requests
  - View maintenance request status
  - View building notices
- **Admin Dashboard**:
  - Assign apartments to residents
  - Post building notices
  - View vacant apartments

## Prerequisites

- Node.js (v16 or higher)
- npm or yarn
- Backend server running on `http://localhost:5000`

## Installation

1. Navigate to the frontend directory:
```bash
cd frontend
```

2. Install dependencies:
```bash
npm install
```

## Running the Application

1. Make sure the backend server is running on port 5000

2. Start the development server:
```bash
npm run dev
```

3. Open your browser and navigate to `http://localhost:3000`

## Building for Production

To create a production build:

```bash
npm run build
```

The built files will be in the `dist` directory. For a deployed frontend, configure
`VITE_API_URL` to the backend origin (for example, `https://<your-backend-host>`,
without a trailing slash or `/api`). The same value is used for REST and Socket.IO.
When unset, the app uses `http://localhost:5000` for local development.

## Backend Configuration

The backend creates missing database tables when it starts. In production, set:

- `DATABASE_URL` to the production database connection string. SQLite is only a local-development fallback.
- `JWT_SECRET_KEY` to a stable, private signing key. Keep it unchanged across restarts and workers.

To initialize an empty building, an operator can make a one-time `POST` to
`/database-setup-migrate` with `X-Setup-Key` set to the backend's `SETUP_SECRET_KEY`.
This seeds the default 10 apartments only if no apartments exist. To create the initial
administrator as part of this step, configure both `INITIAL_ADMIN_EMAIL` and
`INITIAL_ADMIN_PASSWORD`; an existing account is never reset. The setup key is not
required for normal API startup or reads.

## Project Structure

```
frontend/
├── src/
│   ├── components/          # React components
│   │   ├── Login.jsx        # Login page
│   │   ├── Register.jsx     # Registration page
│   │   ├── ResidentDashboard.jsx  # Resident dashboard
│   │   ├── AdminDashboard.jsx     # Admin dashboard
│   │   ├── Layout.jsx       # Main layout with navbar
│   │   ├── ProtectedRoute.jsx     # Route protection
│   │   ├── Auth.css         # Auth page styles
│   │   ├── Layout.css       # Layout styles
│   │   └── Dashboard.css    # Dashboard styles
│   ├── context/
│   │   └── AuthContext.jsx  # Authentication context
│   ├── services/
│   │   └── api.js           # API service layer
│   ├── App.jsx              # Main app component
│   ├── App.css              # Global styles
│   └── main.jsx             # Entry point
├── index.html
├── package.json
├── vite.config.js
└── README.md
```

## API Endpoints

The active app uses `VITE_API_URL` as its backend origin and calls:

- `POST /login`
- `GET /api/user_info`, `GET /api/stats`
- `GET /api/notices`, `POST /api/admin/notices`, `DELETE /api/notices/{id}`
- `GET /api/apartments/vacant`
- `GET /api/admin/users`, `POST /api/admin/add_family`, `DELETE /api/admin/user/{id}`
- `POST /api/admin/private_notice`, `GET /api/my_private_notices`
- `GET/POST /api/complaints`, `PUT /api/complaints/{id}`
- `GET /api/messages`, `POST /api/change_password`
- Socket.IO events: `send_message` and `receive_message`

## Technologies Used

- React 18
- React Router DOM 6
- Axios for API calls
- Vite for build tooling
- Font Awesome for icons

## Notes

- The app uses JWT tokens stored in localStorage for authentication
- Protected routes require authentication
- Admin routes require admin role
- The app automatically redirects to login if the token expires or is invalid

