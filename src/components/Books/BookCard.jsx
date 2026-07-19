import React from 'react';
import { useCart } from '../../context/CartContext';
import { useToast } from '../../context/ToastContext'; // ✅ Import useToast

const BookCard = ({ book }) => {
  const { addItem } = useCart();
  const { showToast } = useToast(); // ✅ Get showToast function

  const handleAddToCart = () => {
    addItem(book);
    // ✅ Show success notification
    showToast(
      `📚 "${book.title.substring(0, 30)}${book.title.length > 30 ? '...' : ''}" added to cart!`,
      'success',
      3000
    );
  };

  return (
    <div className="bg-white rounded-lg shadow-md hover:shadow-xl transition-shadow duration-300 overflow-hidden flex flex-col">
      <div className="relative h-64 bg-gray-100">
        <img
          src={book.image}
          alt={book.title}
          className="w-full h-full object-contain p-4"
          loading="lazy"
        />
        <span className="absolute top-2 right-2 bg-blue-600 text-white text-xs px-2 py-1 rounded-full">
          New
        </span>
      </div>

      <div className="p-4 flex flex-col flex-grow">
        <h3 className="font-semibold text-lg text-gray-800 line-clamp-2 mb-1">{book.title}</h3>
        <p className="text-sm text-gray-600 mb-2">by {book.author}</p>

        <div className="flex items-center justify-between mt-auto pt-2 border-t border-gray-100">
          <span className="text-xl font-bold text-gray-900">
            ${typeof book.price === 'number' ? book.price.toFixed(2) : book.price}
          </span>
          <button
            onClick={handleAddToCart}
            className="bg-blue-600 hover:bg-blue-700 text-white px-4 py-2 rounded-lg text-sm font-medium transition-colors duration-200 flex items-center gap-1"
          >
            <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth={2}
                d="M12 6v6m0 0v6m0-6h6m-6 0H6"
              />
            </svg>
            Add to Cart
          </button>
        </div>
      </div>
    </div>
  );
};

export default BookCard;
