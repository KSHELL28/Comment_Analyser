/**
 * API client for SafeComments AI backend.
 */

const API_BASE = '';

async function fetchJSON(url, options = {}) {
  const response = await fetch(`${API_BASE}${url}`, {
    headers: { 'Accept': 'application/json', ...options.headers },
    ...options,
  });

  if (!response.ok) {
    const error = await response.json().catch(() => ({}));
    throw new Error(error.detail || `Request failed: ${response.status}`);
  }

  return response.json();
}

export async function uploadCSV(file) {
  const formData = new FormData();
  formData.append('file', file);

  const response = await fetch(`${API_BASE}/upload`, {
    method: 'POST',
    body: formData,
  });

  if (!response.ok) {
    const error = await response.json().catch(() => ({}));
    throw new Error(error.detail || 'Upload failed');
  }

  return response.json();
}

export async function getPostStatus(postId) {
  return fetchJSON(`/posts/${postId}/status`);
}

export async function getComments(params = {}) {
  const searchParams = new URLSearchParams();
  Object.entries(params).forEach(([key, value]) => {
    if (value !== undefined && value !== null && value !== '') {
      searchParams.set(key, value);
    }
  });
  return fetchJSON(`/comments?${searchParams.toString()}`);
}

export async function getDashboard(postId) {
  return fetchJSON(`/dashboard?post_id=${postId}`);
}

export async function getAnalysis(commentId) {
  return fetchJSON(`/analysis/${commentId}`);
}

export async function getPosts() {
  // For now we get recent posts by trying sequential IDs
  // In a real app this would be a dedicated endpoint
  const posts = [];
  for (let i = 1; i <= 20; i++) {
    try {
      const status = await getPostStatus(i);
      posts.push(status);
    } catch {
      break;
    }
  }
  return posts;
}
