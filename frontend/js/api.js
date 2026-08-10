const API_URL = 'https://astropos-production.up.railway.app/api/v1';

const API = {
    async getProducts() {
        try {
            const res = await fetch(`${API_URL}/products/`);
            if(!res.ok) throw new Error('Error al cargar productos');
            return await res.json();
        } catch (e) {
            console.error(e);
            return [];
        }
    },

    async getBrandImages() {
        try {
            const res = await fetch(`${API_URL}/brand-images`);
            if(!res.ok) return {};
            return await res.json();
        } catch (e) {
            console.error(e);
            return {};
        }
    },

    async getAnalyticsChart(startDate = null, endDate = null) {
        try {
            let url = `${API_URL}/analytics/chart`;
            const params = new URLSearchParams();
            if (startDate) params.append('start_date', startDate);
            if (endDate) params.append('end_date', endDate);
            if (params.toString()) url += `?${params.toString()}`;
            
            const res = await fetch(url);
            if(!res.ok) return null;
            return await res.json();
        } catch (e) {
            console.error(e);
            return null;
        }
    },

    async getTopProducts(startDate = null, endDate = null) {
        try {
            let url = `${API_URL}/analytics/top-products`;
            const params = new URLSearchParams();
            if (startDate) params.append('start_date', startDate);
            if (endDate) params.append('end_date', endDate);
            if (params.toString()) url += `?${params.toString()}`;
            
            const res = await fetch(url);
            if(!res.ok) return [];
            return await res.json();
        } catch (e) {
            console.error(e);
            return [];
        }
    },

    async updateStock(barcode, newStock) {
        const res = await fetch(`${API_URL}/products/${barcode}/stock`, {
            method: 'PUT',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ stock: newStock })
        });
        if (!res.ok) {
            const error = await res.json();
            throw new Error(error.detail || 'Error al actualizar stock');
        }
        return await res.json();
    },

    async createSale(saleData) {
        const res = await fetch(`${API_URL}/sales/`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                items: saleData.items,
                total: saleData.total,
                payment_method: saleData.paymentMethod
            })
        });
        if (!res.ok) {
            const error = await res.json();
            throw new Error(error.detail || 'Error al crear la venta');
        }
        return await res.json();
    },

    async createCustomProduct(productData) {
        const res = await fetch(`${API_URL}/products/custom/`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(productData)
        });
        if (!res.ok) {
            const error = await res.json();
            throw new Error(error.detail || 'Error al crear producto personalizado');
        }
        return await res.json();
    },

    async getDashboardStats(startDate = null, endDate = null) {
        try {
            let url = `${API_URL}/dashboard-stats/`;
            const params = new URLSearchParams();
            if (startDate) params.append('start_date', startDate);
            if (endDate) params.append('end_date', endDate);
            if (params.toString()) url += `?${params.toString()}`;

            const res = await fetch(url);
            if(!res.ok) return null;
            return await res.json();
        } catch (e) {
            console.error(e);
            return null;
        }
    },

    async getSalesHistory(startDate = null, endDate = null, page = 1, limit = 15, ticketId = null) {
        try {
            let url = `${API_URL}/sales/history`;
            const params = new URLSearchParams();
            if (ticketId) {
                params.append('ticket_id', ticketId);
            } else {
                if (startDate) params.append('start_date', startDate);
                if (endDate) params.append('end_date', endDate);
            }
            params.append('page', page);
            params.append('limit', limit);
            
            if (params.toString()) url += `?${params.toString()}`;

            const res = await fetch(url);
            if(!res.ok) return { items: [], total_pages: 0, page: 1 };
            return await res.json();
        } catch (e) {
            console.error(e);
            return { items: [], total_pages: 0, page: 1 };
        }
    },

    async deleteSales(saleIds) {
        const res = await fetch(`${API_URL}/sales/`, {
            method: 'DELETE',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ sale_ids: saleIds })
        });
        if (!res.ok) {
            const error = await res.json();
            throw new Error(error.detail || 'Error al eliminar ventas');
        }
        return await res.json();
    }
};
