import React from 'react';
import { Link } from 'react-router-dom';
import { useCart } from '../../context/CartContext';

const CartTotal = () => {
  const { totalPrice } = useCart();

  return (
    <div className="border-t p-4 space-y-3">
      <div className="flex justify-between text-lg font-bold">
        <span>Total:</span>
        <span>${totalPrice.toFixed(2)}</span>
      </div>
      <Link
        to="/checkout"
        className="block w-full bg-blue-600 text-white text-center py-3 rounded-lg hover:bg-blue-700 transition"
      >
        Proceed to Checkout
      </Link>
    </div>
  );
};

export default CartTotal;
