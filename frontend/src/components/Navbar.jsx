import React from "react";
import { useNavigate, useLocation } from "react-router-dom";
import { useAuth } from "../contexts/AuthContext";

function Navbar() {
  const navigate = useNavigate();
  const { pathname } = useLocation();
  const { user, logout } = useAuth();

  const link = (to, label) => (
    <button
      onClick={() => navigate(to)}
      className={`px-3 py-1 rounded-lg transition ${
        pathname === to ? "bg-purple-100 text-purple-700" : "hover:bg-purple-50"
      }`}
    >
      {label}
    </button>
  );

  const handleLogout = async () => {
    await logout();
    navigate("/login");
  };

  return (
    <nav className="w-full bg-white/70 backdrop-blur border shadow-sm px-6 py-3 flex justify-between items-center rounded-2xl">
      <h1
        onClick={() => navigate("/")}
        className="text-xl font-bold text-purple-600 cursor-pointer"
      >
        InstaGuardian
      </h1>

      <div className="flex items-center gap-3">
        {user ? (
          <>
            {link("/", "Home")}
            {link("/search", "Search")}
            <button
              onClick={() => navigate(`/profile/${user.id}`)}
              className={`px-3 py-1 rounded-lg transition ${
                pathname.startsWith("/profile")
                  ? "bg-purple-100 text-purple-700"
                  : "hover:bg-purple-50"
              }`}
            >
              Profile
            </button>
            <button
              onClick={handleLogout}
              className="bg-purple-500 text-white px-3 py-1 rounded-lg hover:bg-purple-600"
            >
              Logout
            </button>
          </>
        ) : (
          <>
            {link("/login", "Login")}
            <button
              onClick={() => navigate("/signup")}
              className="bg-purple-500 text-white px-3 py-1 rounded-lg hover:bg-purple-600"
            >
              Sign Up
            </button>
          </>
        )}
      </div>
    </nav>
  );
}

export default Navbar;
