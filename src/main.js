// src/main.js

// ✅ Import styles, assets, and modules
import './style.scss';
import products from './products.json';
import { showProductContainer } from "./homeProductsCards";
import viteLogo from '/vite.svg';
import javascriptLogo from './javascript.svg';

// ✅ Render static JSON (local development mode)
showProductContainer(products);

// ✅ Django + Vite hybrid: Fetch dynamic products via API
document.addEventListener('DOMContentLoaded', () => {

    // 1️⃣ Function to fetch and render products (works with both local & Django API)
    async function fetchProducts() {
        const apiBase = import.meta.env.VITE_API_BASE_URL || '';
        const endpoint = `${apiBase}/api/products/`;

        try {
            const response = await fetch(endpoint, {
                headers: {
                    'Accept': 'application/json',
                },
                credentials: 'include', // ensures cookies/CSRF tokens flow properly in Django
            });

            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }

            const products = await response.json();
            if (Array.isArray(products) && products.length > 0) {
                renderProducts(products);
            } else {
                document.getElementById('product-list-container').innerHTML =
                    '<p>No products found. Please check back later.</p>';
            }

        } catch (error) {
            console.error('❌ Failed to fetch products:', error);
            const container = document.getElementById('product-list-container');
            if (container) {
                container.innerHTML = '<p>Error loading products. Please try again later.</p>';
            }
        }
    }

    // 2️⃣ Function to render products dynamically
    function renderProducts(products) {
        const container = document.getElementById('product-list-container');
        if (!container) {
            console.warn('⚠️ product-list-container not found in DOM.');
            return;
        }

        let html = '';
        products.forEach(product => {
            html += `
                <div class="product-card" data-id="${product.id}">
                    <img src="${product.image || '/static/images/placeholder.png'}" alt="${product.name}">
                    <h2>${product.name}</h2>
                    <p>${product.description ? product.description.substring(0, 50) : 'No description available'}...</p>
                    <span class="price">$${product.price}</span>
                    <button class="add-to-cart-btn" data-id="${product.id}">Add to Cart</button>
                </div>
            `;
        });

        container.innerHTML = html;

        // ✅ Attach click listeners instead of inline onclick
        const buttons = container.querySelectorAll('.add-to-cart-btn');
        buttons.forEach(btn => {
            btn.addEventListener('click', () => addToCart(btn.dataset.id));
        });

        // ✅ Re-initialize GSAP or any DOM-based animations after update
        // initGSAPAnimations(); 
    }

    // 3️⃣ Add to cart functionality (with CSRF token for Django)
    async function addToCart(productId, quantity = 1) {
        const apiBase = import.meta.env.VITE_API_BASE_URL || '';
        const endpoint = `${apiBase}/api/cart/`;

        try {
            const csrfToken = getCookie('csrftoken');

            const response = await fetch(endpoint, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'X-CSRFToken': csrfToken,
                },
                credentials: 'include', // Django session support
                body: JSON.stringify({
                    product_id: productId,
                    quantity: quantity,
                }),
            });

            if (response.status === 201 || response.ok) {
                alert('✅ Product added to cart!');
            } else {
                const error = await response.json();
                console.warn('Add to cart error:', error);
                alert(`❌ Failed to add to cart: ${error.detail || JSON.stringify(error)}`);
            }
        } catch (error) {
            console.error('❌ Cart API error:', error);
            alert('Error adding to cart. Please try again.');
        }
    }

    // 4️⃣ Helper to get CSRF token from cookies
    function getCookie(name) {
        let cookieValue = null;
        if (document.cookie && document.cookie !== '') {
            const cookies = document.cookie.split(';');
            for (let i = 0; i < cookies.length; i++) {
                const cookie = cookies[i].trim();
                if (cookie.startsWith(name + '=')) {
                    cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                    break;
                }
            }
        }
        return cookieValue;
    }

    // ✅ Expose addToCart globally (for compatibility with inline buttons or other modules)
    window.addToCart = addToCart;

    // ✅ Initialize product fetching on page load
    fetchProducts();
});

// ✅ Your GSAP animations or other frontend logic here
// Example:
// import { gsap } from "gsap";
// gsap.from(".product-card", { opacity: 0, y: 50, duration: 0.6, stagger: 0.1 });
