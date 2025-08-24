// Global variables
let orderItemCount = 0;
let searchTimeouts = {};

// Initialize the application
document.addEventListener('DOMContentLoaded', function() {
    // Add first order item on order page
    if (document.getElementById('orderForm')) {
        addOrderItem();
    }
    
    // Initialize product search functionality
    initializeProductSearch();
    
    // Initialize order calculations
    initializeOrderCalculations();
    
    // Initialize form validations
    initializeFormValidations();
});

// Add new order item row
function addOrderItem() {
    orderItemCount++;
    const container = document.getElementById('orderItemsContainer');
    
    const itemHtml = `
        <div class="order-item-row" id="orderItem${orderItemCount}">
            <div class="row align-items-end">
                <div class="col-md-4">
                    <label class="form-label">Product Search</label>
                    <div class="position-relative">
                        <input type="text" class="form-control product-search" 
                               placeholder="Search products..." 
                               data-item="${orderItemCount}">
                        <div class="product-search-dropdown" id="dropdown${orderItemCount}"></div>
                    </div>
                    <input type="hidden" name="product_id[]" class="product-id">
                    <input type="hidden" name="product_name[]" class="product-name">
                    <input type="hidden" name="product_code[]" class="product-code">
                </div>
                <div class="col-md-2">
                    <label class="form-label">Quantity</label>
                    <input type="number" name="quantity[]" class="form-control quantity" 
                           min="1" value="1" required>
                </div>
                <div class="col-md-2">
                    <label class="form-label">Unit Price (Rs)</label>
                    <input type="number" name="unit_price[]" class="form-control unit-price" 
                           min="0" step="0.01" required>
                </div>
                <div class="col-md-2">
                    <label class="form-label">Line Total</label>
                    <div class="form-control-plaintext line-total">Rs 0.00</div>
                </div>
                <div class="col-md-2">
                    <button type="button" class="btn remove-item-btn" 
                            onclick="removeOrderItem(${orderItemCount})" 
                            title="Remove Item">
                        <i class="fas fa-times"></i>
                    </button>
                </div>
            </div>
        </div>
    `;
    
    container.insertAdjacentHTML('beforeend', itemHtml);
    
    // Initialize product search for the new item
    initializeProductSearchForItem(orderItemCount);
    
    // Initialize calculations for the new item
    initializeCalculationsForItem(orderItemCount);
}

// Remove order item
function removeOrderItem(itemId) {
    const itemElement = document.getElementById(`orderItem${itemId}`);
    if (itemElement) {
        itemElement.remove();
        calculateOrderTotal();
        
        // Ensure at least one item exists
        const remainingItems = document.querySelectorAll('.order-item-row');
        if (remainingItems.length === 0) {
            addOrderItem();
        }
    }
}

// Initialize product search functionality
function initializeProductSearch() {
    document.addEventListener('input', function(e) {
        if (e.target.classList.contains('product-search')) {
            const itemId = e.target.getAttribute('data-item');
            handleProductSearch(e.target, itemId);
        }
    });
    
    document.addEventListener('click', function(e) {
        if (!e.target.closest('.position-relative')) {
            hideAllDropdowns();
        }
    });
}

// Initialize product search for specific item
function initializeProductSearchForItem(itemId) {
    const searchInput = document.querySelector(`#orderItem${itemId} .product-search`);
    if (searchInput) {
        searchInput.addEventListener('input', function() {
            handleProductSearch(this, itemId);
        });
    }
}

// Handle product search
function handleProductSearch(input, itemId) {
    const query = input.value.trim();
    const dropdown = document.getElementById(`dropdown${itemId}`);
    
    // Clear previous timeout
    if (searchTimeouts[itemId]) {
        clearTimeout(searchTimeouts[itemId]);
    }
    
    if (query.length < 2) {
        dropdown.style.display = 'none';
        return;
    }
    
    // Set new timeout
    searchTimeouts[itemId] = setTimeout(() => {
        searchProducts(query, itemId);
    }, 300);
}

// Search products via API
async function searchProducts(query, itemId) {
    try {
        const response = await fetch(`/api/products/search?q=${encodeURIComponent(query)}`);
        const products = await response.json();
        displayProductResults(products, itemId);
    } catch (error) {
        console.error('Error searching products:', error);
    }
}

// Display product search results
function displayProductResults(products, itemId) {
    const dropdown = document.getElementById(`dropdown${itemId}`);
    
    if (products.length === 0) {
        dropdown.innerHTML = '<div class="product-search-item">No products found</div>';
        dropdown.style.display = 'block';
        return;
    }
    
    const resultsHtml = products.map(product => 
        `<div class="product-search-item" data-product='${JSON.stringify(product)}' data-item="${itemId}">
            <strong>${product.code}</strong> - ${product.description}
            <br><small class="text-muted">Rs ${parseFloat(product.price).toFixed(2)}</small>
        </div>`
    ).join('');
    
    dropdown.innerHTML = resultsHtml;
    dropdown.style.display = 'block';
    
    // Add click handlers for search results
    dropdown.querySelectorAll('.product-search-item').forEach(item => {
        item.addEventListener('click', function() {
            if (this.dataset.product) {
                selectProduct(JSON.parse(this.dataset.product), itemId);
            }
        });
    });
}

// Select a product from search results
function selectProduct(product, itemId) {
    const itemElement = document.getElementById(`orderItem${itemId}`);
    
    // Update hidden fields
    itemElement.querySelector('.product-id').value = product.id;
    itemElement.querySelector('.product-name').value = product.description;
    itemElement.querySelector('.product-code').value = product.code;
    
    // Update visible fields
    itemElement.querySelector('.product-search').value = product.display;
    itemElement.querySelector('.unit-price').value = parseFloat(product.price).toFixed(2);
    
    // Hide dropdown
    document.getElementById(`dropdown${itemId}`).style.display = 'none';
    
    // Recalculate totals
    calculateLineTotal(itemId);
    calculateOrderTotal();
}

// Hide all dropdowns
function hideAllDropdowns() {
    document.querySelectorAll('.product-search-dropdown').forEach(dropdown => {
        dropdown.style.display = 'none';
    });
}

// Initialize order calculations
function initializeOrderCalculations() {
    document.addEventListener('input', function(e) {
        if (e.target.classList.contains('quantity') || e.target.classList.contains('unit-price')) {
            const itemElement = e.target.closest('.order-item-row');
            const itemId = itemElement.id.replace('orderItem', '');
            calculateLineTotal(itemId);
            calculateOrderTotal();
        }
    });
}

// Initialize calculations for specific item
function initializeCalculationsForItem(itemId) {
    const itemElement = document.getElementById(`orderItem${itemId}`);
    const qtyInput = itemElement.querySelector('.quantity');
    const priceInput = itemElement.querySelector('.unit-price');
    
    [qtyInput, priceInput].forEach(input => {
        input.addEventListener('input', function() {
            calculateLineTotal(itemId);
            calculateOrderTotal();
        });
    });
}

// Calculate line total for an item
function calculateLineTotal(itemId) {
    const itemElement = document.getElementById(`orderItem${itemId}`);
    const qty = parseFloat(itemElement.querySelector('.quantity').value) || 0;
    const unitPrice = parseFloat(itemElement.querySelector('.unit-price').value) || 0;
    const lineTotal = qty * unitPrice;
    
    itemElement.querySelector('.line-total').textContent = `Rs ${lineTotal.toFixed(2)}`;
}

// Calculate order total
function calculateOrderTotal() {
    let total = 0;
    
    document.querySelectorAll('.order-item-row').forEach(item => {
        const qty = parseFloat(item.querySelector('.quantity').value) || 0;
        const unitPrice = parseFloat(item.querySelector('.unit-price').value) || 0;
        total += qty * unitPrice;
    });
    
    const totalElement = document.getElementById('orderTotal');
    if (totalElement) {
        totalElement.textContent = `Rs ${total.toFixed(2)}`;
    }
}

// Initialize form validations
function initializeFormValidations() {
    const orderForm = document.getElementById('orderForm');
    if (orderForm) {
        orderForm.addEventListener('submit', function(e) {
            if (!validateOrderForm()) {
                e.preventDefault();
            }
        });
    }
}

// Validate order form
function validateOrderForm() {
    const customerName = document.getElementById('customerName').value.trim();
    if (!customerName) {
        alert('Please enter customer name');
        return false;
    }
    
    const orderItems = document.querySelectorAll('.order-item-row');
    let hasValidItem = false;
    
    for (let item of orderItems) {
        const productName = item.querySelector('.product-name').value.trim();
        const productSearch = item.querySelector('.product-search').value.trim();
        const qty = parseFloat(item.querySelector('.quantity').value) || 0;
        const unitPrice = parseFloat(item.querySelector('.unit-price').value) || 0;
        
        if ((productName || productSearch) && qty > 0 && unitPrice >= 0) {
            // If product name is empty but search has value, use search value
            if (!productName && productSearch) {
                item.querySelector('.product-name').value = productSearch;
            }
            hasValidItem = true;
        }
    }
    
    if (!hasValidItem) {
        alert('Please add at least one valid product with quantity and price');
        return false;
    }
    
    return true;
}

// Product management functions
function editProduct(productId) {
    const row = document.querySelector(`tr[data-product-id="${productId}"]`);
    const cells = row.querySelectorAll('td');
    
    // Get current values
    const code = cells[0].textContent.trim();
    const description = cells[1].textContent.trim();
    const price = cells[2].textContent.replace('Rs ', '').replace(',', '');
    
    // Create edit form
    const form = document.createElement('form');
    form.method = 'POST';
    form.action = `/edit_product/${productId}`;
    form.className = 'row g-2';
    
    form.innerHTML = `
        <div class="col-md-3">
            <input type="text" name="code" class="form-control form-control-sm" value="${code}" placeholder="Code">
        </div>
        <div class="col-md-4">
            <input type="text" name="description" class="form-control form-control-sm" value="${description}" required>
        </div>
        <div class="col-md-2">
            <input type="number" name="price" class="form-control form-control-sm" value="${price}" step="0.01" min="0" required>
        </div>
        <div class="col-md-3">
            <button type="submit" class="btn btn-success btn-sm me-1">Save</button>
            <button type="button" class="btn btn-secondary btn-sm" onclick="cancelEdit(${productId})">Cancel</button>
        </div>
    `;
    
    // Replace row content
    const newRow = document.createElement('tr');
    newRow.setAttribute('data-product-id', productId);
    const newCell = document.createElement('td');
    newCell.colSpan = 4;
    newCell.appendChild(form);
    newRow.appendChild(newCell);
    
    row.parentNode.replaceChild(newRow, row);
}

function cancelEdit(productId) {
    location.reload();
}

function deleteProduct(productId, productName) {
    if (confirm(`Are you sure you want to delete "${productName}"?`)) {
        const form = document.createElement('form');
        form.method = 'POST';
        form.action = `/delete_product/${productId}`;
        document.body.appendChild(form);
        form.submit();
    }
}

// Order history functions
function filterOrders() {
    document.getElementById('orderFilters').submit();
}

function clearFilters() {
    document.getElementById('search').value = '';
    document.getElementById('date_from').value = '';
    document.getElementById('date_to').value = '';
    document.getElementById('orderFilters').submit();
}

// Utility functions
function formatCurrency(amount) {
    return `Rs ${parseFloat(amount).toLocaleString('en-PK', {minimumFractionDigits: 2, maximumFractionDigits: 2})}`;
}

function showLoading(element) {
    element.innerHTML = '<span class="spinner-border spinner-border-sm" role="status" aria-hidden="true"></span> Loading...';
}

function hideLoading(element, originalText) {
    element.innerHTML = originalText;
}

// Toast notifications
function showToast(message, type = 'info') {
    const toastContainer = document.getElementById('toastContainer');
    if (!toastContainer) {
        const container = document.createElement('div');
        container.id = 'toastContainer';
        container.className = 'position-fixed top-0 end-0 p-3';
        container.style.zIndex = '9999';
        document.body.appendChild(container);
    }
    
    const toast = document.createElement('div');
    toast.className = `toast align-items-center text-white bg-${type} border-0`;
    toast.setAttribute('role', 'alert');
    toast.innerHTML = `
        <div class="d-flex">
            <div class="toast-body">${message}</div>
            <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast"></button>
        </div>
    `;
    
    document.getElementById('toastContainer').appendChild(toast);
    
    const bsToast = new bootstrap.Toast(toast);
    bsToast.show();
    
    toast.addEventListener('hidden.bs.toast', function() {
        toast.remove();
    });
}
