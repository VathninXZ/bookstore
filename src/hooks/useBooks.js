import { useState, useEffect } from 'react';
import { booksAPI } from '../services/api';

export const useBooks = () => {
  const [books, setBooks] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    const fetchBooks = async () => {
      try {
        setLoading(true);
        setError(null);
        const data = await booksAPI.getAll();
        setBooks(data);
      } catch (err) {
        setError(err.message || 'Failed to fetch books');
        console.error('❌ Fetch error:', err);
      } finally {
        setLoading(false);
      }
    };

    fetchBooks();
  }, []);

  return { books, loading, error };
};
