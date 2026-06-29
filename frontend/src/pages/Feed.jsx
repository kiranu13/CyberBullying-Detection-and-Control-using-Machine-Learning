import React, { useEffect, useState } from "react";
import axios from "axios";
import { useAuth } from "../contexts/AuthContext";
import Stories from "../components/Stories";
import PostCard from "../components/PostCard";

function Feed() {
  const { user, loading } = useAuth();
  const [posts, setPosts] = useState([]);
  const [mediaFile, setMediaFile] = useState(null);
  const [mediaType, setMediaType] = useState("");
  const [caption, setCaption] = useState("");
  const [preview, setPreview] = useState(null);
  const [uploading, setUploading] = useState(false);

  useEffect(() => {
    return () => {
      if (preview) {
        URL.revokeObjectURL(preview);
      }
    };
  }, [preview]);

  useEffect(() => {
    if (user) {
      fetchPosts();
    } else {
      setPosts([]);
    }
  }, [user]);

  const fetchPosts = async () => {
    try {
      const response = await axios.get("/api/posts/");
      setPosts(response.data.results || response.data);
    } catch (error) {
      console.error("Error fetching posts:", error);
    }
  };

  const handleMediaChange = (event) => {
    const file = event.target.files[0];

    if (preview) {
      URL.revokeObjectURL(preview);
    }

    if (!file) {
      setMediaFile(null);
      setMediaType("");
      setPreview(null);
      return;
    }

    setMediaFile(file);
    setMediaType(file.type.startsWith("video/") ? "video" : "image");
    setPreview(URL.createObjectURL(file));
  };

  const handleCreatePost = async (event) => {
    event.preventDefault();

    if (!user) {
      alert("Please log in before uploading a post.");
      return;
    }

    if (!mediaFile || !mediaType) {
      alert("Please select an image or video");
      return;
    }

    setUploading(true);
    try {
      const formData = new FormData();
      formData.append(mediaType, mediaFile);
      if (caption.trim()) {
        formData.append("caption", caption.trim());
      }

      await axios.post("/api/posts/create/", formData);
      setMediaFile(null);
      setMediaType("");
      setCaption("");
      if (preview) {
        URL.revokeObjectURL(preview);
      }
      setPreview(null);
      fetchPosts();
    } catch (error) {
      console.error("Post upload error:", error);
      const errorMessage =
        error.response?.data?.error ||
        error.response?.data?.detail ||
        error.response?.data?.message ||
        (error.response?.data
          ? JSON.stringify(error.response.data)
          : error.message);
      alert("Error uploading post: " + errorMessage);
    } finally {
      setUploading(false);
    }
  };

  return (
    <div className="space-y-6">
      {loading ? (
        <div className="bg-white p-4 rounded-xl shadow">Loading...</div>
      ) : null}

      <div className="bg-white p-4 rounded-xl shadow">
        <h2 className="text-lg font-semibold mb-3">Create Post</h2>
        {!user && (
          <p className="text-sm text-red-600 mb-3">
            Log in first to upload posts and interact with the feed.
          </p>
        )}
        <form onSubmit={handleCreatePost} className="space-y-3">
          <input
            type="file"
            accept="image/*,video/*"
            onChange={handleMediaChange}
            className="w-full"
            required
          />

          {preview &&
            (mediaType === "video" ? (
              <video src={preview} controls className="w-full rounded-lg bg-black" />
            ) : (
              <img src={preview} alt="Preview" className="w-full rounded-lg" />
            ))}

          <textarea
            value={caption}
            onChange={(event) => setCaption(event.target.value)}
            placeholder="Write a caption with hashtags like #nature #weekend"
            className="w-full p-2 border rounded-lg"
            rows="3"
          />

          <button
            type="submit"
            disabled={uploading || !mediaFile || !user}
            className="bg-purple-500 text-white px-4 py-2 rounded-lg hover:bg-purple-600 disabled:opacity-50"
          >
            {uploading ? "Uploading..." : "Upload Image/Video"}
          </button>
        </form>
      </div>

      {user ? <Stories /> : null}

      {posts.map((post) => (
        <PostCard key={post.id} post={post} onUpdate={fetchPosts} />
      ))}
    </div>
  );
}

export default Feed;
