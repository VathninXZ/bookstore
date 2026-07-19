// src/services/api.js
const API_BASE_URL = 'http://localhost:8000/api';

export const apiCall = async (endpoint, options = {}) => {
  const url = `${API_BASE_URL}${endpoint}`;

  // Clone headers to avoid mutation issues
  const headers = {
    'Content-Type': 'application/json',
    ...options.headers,
  };

  const config = {
    method: options.method || 'GET',
    headers: headers,
    ...options,
  };

  // Properly handle body
  if (options.body !== undefined && options.body !== null) {
    if (typeof options.body === 'object') {
      config.body = JSON.stringify(options.body);
    } else {
      config.body = options.body;
    }
  }

  try {
    console.log('📤 Request:', {
      url,
      method: config.method,
      headers: config.headers,
      body: config.body ? config.body.substring(0, 200) : null,
    });

    const response = await fetch(url, config);

    let data;
    try {
      const text = await response.text();
      data = text ? JSON.parse(text) : {};
    } catch {
      data = {};
    }

    if (!response.ok) {
      let errorMessage = 'Request failed';
      if (data.detail) {
        if (Array.isArray(data.detail)) {
          errorMessage = data.detail
            .map((err) => {
              if (typeof err === 'string') return err;
              return err.msg || err.message || JSON.stringify(err);
            })
            .join(', ');
        } else if (typeof data.detail === 'string') {
          errorMessage = data.detail;
        } else {
          errorMessage = JSON.stringify(data.detail);
        }
      } else if (data.message) {
        errorMessage = data.message;
      }
      throw new Error(errorMessage);
    }

    return data;
  } catch (error) {
    console.error('❌ API Error:', error);
    throw error;
  }
};

// ==================== Auth API ====================

export const authAPI = {
  register: (userData) => {
    return apiCall('/auth/register', {
      method: 'POST',
      body: userData,
    });
  },

  login: (username, password) => {
    return apiCall('/auth/login', {
      method: 'POST',
      body: { username, password },
    });
  },

  getProfile: (token) => {
    return apiCall('/auth/me', {
      headers: {
        Authorization: `Bearer ${token}`,
      },
    });
  },

  updateProfile: (userData, token) => {
    return apiCall('/auth/me', {
      method: 'PUT',
      headers: {
        Authorization: `Bearer ${token}`,
      },
      body: userData,
    });
  },

  deleteAccount: (token) => {
    return apiCall('/auth/me', {
      method: 'DELETE',
      headers: {
        Authorization: `Bearer ${token}`,
      },
    });
  },

  logout: (token) => {
    return apiCall('/auth/logout', {
      method: 'POST',
      headers: {
        Authorization: `Bearer ${token}`,
      },
    });
  },

  refreshToken: (refreshToken) => {
    return apiCall('/auth/refresh', {
      method: 'POST',
      body: { refresh_token: refreshToken },
    });
  },
};

// ==================== Books API ====================

export const booksAPI = {
  getAll: () => {
    return apiCall('/books');
  },

  getById: (id) => {
    return apiCall(`/books/${id}`);
  },
};

// ==================== Orders API ====================

export const ordersAPI = {
  create: (orderData, token) => {
    return apiCall('/orders', {
      method: 'POST',
      headers: {
        Authorization: `Bearer ${token}`,
      },
      body: orderData,
    });
  },

  getAll: (token) => {
    return apiCall('/orders', {
      headers: {
        Authorization: `Bearer ${token}`,
      },
    });
  },

  getById: (id, token) => {
    return apiCall(`/orders/${id}`, {
      headers: {
        Authorization: `Bearer ${token}`,
      },
    });
  },
};

// ==================== Admin API ====================

export const adminAPI = {
  // Book Management
  createBook: (bookData, token) => {
    console.log('📚 Creating book with data:', bookData);
    // Ensure all fields are present with correct types
    const cleanData = {
      title: bookData.title?.trim() || '',
      author: bookData.author?.trim() || '',
      price: typeof bookData.price === 'number' ? bookData.price : parseFloat(bookData.price) || 0,
      currency: bookData.currency || 'USD',
      image: bookData.image?.trim() || '',
      description: bookData.description?.trim() || '',
      category: bookData.category?.trim() || '',
      stock: typeof bookData.stock === 'number' ? bookData.stock : parseInt(bookData.stock) || 0,
    };
    console.log('📚 Clean data:', cleanData);

    return apiCall('/admin/books', {
      method: 'POST',
      headers: {
        Authorization: `Bearer ${token}`,
      },
      body: cleanData,
    });
  },

  updateBook: (bookId, bookData, token) => {
    const cleanData = {
      title: bookData.title?.trim() || '',
      author: bookData.author?.trim() || '',
      price: typeof bookData.price === 'number' ? bookData.price : parseFloat(bookData.price) || 0,
      currency: bookData.currency || 'USD',
      image: bookData.image?.trim() || '',
      description: bookData.description?.trim() || '',
      category: bookData.category?.trim() || '',
      stock: typeof bookData.stock === 'number' ? bookData.stock : parseInt(bookData.stock) || 0,
    };
    return apiCall(`/admin/books/${bookId}`, {
      method: 'PUT',
      headers: {
        Authorization: `Bearer ${token}`,
      },
      body: cleanData,
    });
  },

  deleteBook: (bookId, token) => {
    return apiCall(`/admin/books/${bookId}`, {
      method: 'DELETE',
      headers: {
        Authorization: `Bearer ${token}`,
      },
    });
  },

  // Order Management
  getAllOrders: (token) => {
    return apiCall('/admin/orders', {
      headers: {
        Authorization: `Bearer ${token}`,
      },
    });
  },

  updateOrderStatus: (orderId, status, token) => {
    return apiCall(`/admin/orders/${orderId}/status`, {
      method: 'PATCH',
      headers: {
        Authorization: `Bearer ${token}`,
      },
      body: { status },
    });
  },

  // User Management
  getAllUsers: (token) => {
    return apiCall('/admin/users', {
      headers: {
        Authorization: `Bearer ${token}`,
      },
    });
  },

  toggleUserStatus: (userId, isActive, token) => {
    return apiCall(`/admin/users/${userId}/status`, {
      method: 'PATCH',
      headers: {
        Authorization: `Bearer ${token}`,
      },
      body: { is_active: isActive },
    });
  },

  toggleAdminStatus: (userId, isAdmin, token) => {
    return apiCall(`/admin/users/${userId}/admin`, {
      method: 'PATCH',
      headers: {
        Authorization: `Bearer ${token}`,
      },
      body: { is_admin: isAdmin },
    });
  },
};

// ==================== Combined API Export ====================

export const api = {
  auth: authAPI,
  books: booksAPI,
  orders: ordersAPI,
  admin: adminAPI,
};
