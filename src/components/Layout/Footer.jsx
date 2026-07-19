import React from 'react';

const Footer = () => {
  const currentYear = new Date().getFullYear();

  return (
    <footer className="bg-gray-900 text-white py-6 mt-12">
      <div className="container mx-auto px-4">
        <div className="flex flex-col md:flex-row justify-between items-center">
          <div className="flex items-center gap-2">
            <span className="text-xl">📚</span>
            <span className="font-semibold">Bookstore</span>
          </div>

          <div className="text-sm text-gray-400 mt-2 md:mt-0">
            &copy; {currentYear} Bookstore. All rights reserved.
          </div>

          <div className="flex gap-4 mt-2 md:mt-0">
            <a href="#" className="text-gray-400 hover:text-white transition text-sm">
              Privacy
            </a>
            <a href="#" className="text-gray-400 hover:text-white transition text-sm">
              Terms
            </a>
            <a href="#" className="text-gray-400 hover:text-white transition text-sm">
              Contact
            </a>
          </div>
        </div>
      </div>
    </footer>
  );
};

export default Footer;
