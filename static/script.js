document.addEventListener('DOMContentLoaded', () => {
    const orderTypeSelect = document.getElementById('order_type');
    const priceRow = document.getElementById('priceRow');
    const priceGroup = document.getElementById('priceGroup');
    const stopPriceGroup = document.getElementById('stopPriceGroup');
    const priceInput = document.getElementById('price');
    const stopPriceInput = document.getElementById('stop_price');
    
    const form = document.getElementById('tradeForm');
    const submitBtn = document.getElementById('submitBtn');
    const btnText = document.querySelector('.btn-text');
    const spinner = document.querySelector('.spinner');
    
    const toast = document.getElementById('toast');
    const toastMessage = document.getElementById('toastMessage');

    // Dynamic Form Layout Handling
    function updateFields() {
        const type = orderTypeSelect.value;
        
        // Reset requirements and visibility
        priceGroup.style.display = 'none';
        stopPriceGroup.style.display = 'none';
        priceRow.style.display = 'none';
        priceInput.required = false;
        stopPriceInput.required = false;

        if (type === 'LIMIT') {
            priceRow.style.display = 'flex';
            priceGroup.style.display = 'flex';
            priceInput.required = true;
        } else if (type === 'STOP_MARKET') {
            priceRow.style.display = 'flex';
            stopPriceGroup.style.display = 'flex';
            stopPriceInput.required = true;
        } else if (type === 'STOP') {
            priceRow.style.display = 'flex';
            priceGroup.style.display = 'flex';
            stopPriceGroup.style.display = 'flex';
            priceInput.required = true;
            stopPriceInput.required = true;
        }
    }

    orderTypeSelect.addEventListener('change', updateFields);
    updateFields(); // Init

    // Submit Handling
    form.addEventListener('submit', async (e) => {
        e.preventDefault();
        
        // UI Loading State
        submitBtn.disabled = true;
        btnText.textContent = 'DEPLOYING...';
        spinner.style.display = 'block';
        toast.classList.remove('show');

        const formData = new FormData(form);
        const data = Object.fromEntries(formData.entries());

        try {
            const response = await fetch('/api/trade', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(data)
            });

            const result = await response.json();

            showToast(
                result.success ? `✅ Order Submitted! ID: ${result.data.orderId}` : `❌ Failed: ${result.error}`, 
                result.success ? 'success' : 'error'
            );

            if(result.success) form.reset();
            updateFields();

        } catch (error) {
            showToast(`❌ Network Error: Could not connect to API.`, 'error');
        } finally {
            // Revert UI Loading State
            submitBtn.disabled = false;
            btnText.textContent = 'DEPLOY ORDER';
            spinner.style.display = 'none';
        }
    });

    // Toast Notification System
    function showToast(message, type) {
        toastMessage.textContent = message;
        toast.className = `toast show ${type}`;
        
        setTimeout(() => {
            toast.classList.remove('show');
        }, 5000);
    }
});
