import React, { useEffect, useState } from "react";
import { useNavigate, Navigate } from "react-router-dom";
import { useAuth } from "../contexts/AuthContext";

function Signup() {
  const navigate = useNavigate();
  const { signup, user, loading } = useAuth();
  const [formData, setFormData] = useState({
    username: "",
    email: "",
    bio: "",
    password: "",
    password2: "",
    profile_picture: null,
  });
  const [imagePreview, setImagePreview] = useState("");
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    return () => {
      if (imagePreview) {
        URL.revokeObjectURL(imagePreview);
      }
    };
  }, [imagePreview]);

  if (!loading && user) {
    return <Navigate to="/" replace />;
  }

  const handleChange = (e) => {
    const { name, value, files } = e.target;

    if (name === "profile_picture") {
      const file = files?.[0] || null;

      if (imagePreview) {
        URL.revokeObjectURL(imagePreview);
      }

      setFormData({
        ...formData,
        profile_picture: file,
      });
      setImagePreview(file ? URL.createObjectURL(file) : "");
      return;
    }

    setFormData({
      ...formData,
      [name]: value,
    });
  };

  const handleSignup = async () => {
    if (formData.password !== formData.password2) {
      setError("Passwords do not match.");
      return;
    }

    setSubmitting(true);
    setError("");

    const result = await signup(formData);

    if (result.success) {
      navigate("/");
    } else {
      setError(result.error || "Signup failed");
    }

    setSubmitting(false);
  };

  return (
    <div className="flex justify-center mt-12">
      <div className="bg-white p-8 rounded-2xl shadow-xl w-96 text-center">
        <h1 className="text-2xl font-bold text-purple-600 mb-6">
          Create Account
        </h1>

        {imagePreview ? (
          <img
            src={imagePreview}
            alt="Profile preview"
            className="w-24 h-24 rounded-full object-cover mx-auto mb-4 border"
          />
        ) : (
          <div className="w-24 h-24 rounded-full bg-gray-200 flex items-center justify-center text-gray-500 font-semibold mx-auto mb-4">
            Photo
          </div>
        )}

        <input
          type="file"
          name="profile_picture"
          accept="image/*"
          onChange={handleChange}
          className="w-full p-2 mb-3 border rounded-lg"
        />

        <input
          type="text"
          name="username"
          placeholder="Username"
          value={formData.username}
          onChange={handleChange}
          className="w-full p-2 mb-3 border rounded-lg"
        />

        <input
          type="email"
          name="email"
          placeholder="Email"
          value={formData.email}
          onChange={handleChange}
          className="w-full p-2 mb-3 border rounded-lg"
        />

        <textarea
          name="bio"
          placeholder="Bio with hashtags like #creator #photography"
          value={formData.bio}
          onChange={handleChange}
          className="w-full p-2 mb-3 border rounded-lg"
          rows="3"
        />

        <input
          type="password"
          name="password"
          placeholder="Password"
          value={formData.password}
          onChange={handleChange}
          className="w-full p-2 mb-3 border rounded-lg"
        />

        <input
          type="password"
          name="password2"
          placeholder="Confirm Password"
          value={formData.password2}
          onChange={handleChange}
          className="w-full p-2 mb-4 border rounded-lg"
        />

        {error && (
          <p className="text-sm text-red-600 mb-3">{error}</p>
        )}

        <button
          onClick={handleSignup}
          disabled={submitting}
          className="w-full bg-gradient-to-r from-purple-500 to-pink-500 text-white py-2 rounded-lg hover:opacity-90 mb-3 disabled:opacity-50"
        >
          {submitting ? "Signing up..." : "Sign Up"}
        </button>

        <p className="text-sm">
          Already have an account?{" "}
          <span
            onClick={() => navigate("/login")}
            className="text-purple-600 cursor-pointer font-semibold"
          >
            Login
          </span>
        </p>
      </div>
    </div>
  );
}

export default Signup;
