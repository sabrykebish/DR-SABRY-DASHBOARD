// ============================================================
// 1. عنوان الـ API (الخادم المحلي)
// ============================================================
const API_URL = 'http://127.0.0.1:5000/api/dashboard';

// ============================================================
// 2. عرض التاريخ والوقت في الهيدر
// ============================================================
function updateDateTime() {
    const now = new Date();
    const formatted = now.toLocaleString('ar-EG', {
        weekday: 'long',
        year: 'numeric',
        month: 'long',
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit',
        second: '2-digit'
    });
    document.getElementById('dateTime').textContent = formatted;
}
updateDateTime();
setInterval(updateDateTime, 1000);

// ============================================================
// 3. جلب البيانات من الـ API
// ============================================================
async function fetchDashboardData() {
    try {
        const response = await fetch(API_URL);
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        const data = await response.json();
        
        if (data.error) {
            console.error('خطأ من الخادم:', data.error);
            showError('حدث خطأ في تحميل البيانات. تأكد من تشغيل الخادم.');
            return;
        }
        
        updateDashboard(data);
        renderInventoryTable(data.inventory);
        updateCharts(data);
        
    } catch (error) {
        console.error('خطأ في جلب البيانات:', error);
        showError('حدث خطأ في الاتصال بالخادم. تأكد من تشغيل الخادم (python app.py)');
    }
}

// ============================================================
// 4. تحديث البطاقات والمؤشرات
// ============================================================
function updateDashboard(data) {
    document.querySelector('header h1').textContent = `🧴 ${data.companyName || 'DR SABRY KEBISH DASHBOARD PRO'}`;
    document.querySelector('header p').textContent = `نشاط: ${data.activity || 'مستحضرات تجميل'}`;
    
    document.getElementById('totalRevenue').textContent = formatNumber(data.totalRevenue || 0);
    document.getElementById('totalProfit').textContent = formatNumber(data.totalProfit || 0);
    document.getElementById('totalExpenses').textContent = formatNumber(data.totalExpenses || 0);
    document.getElementById('cashBalance').textContent = formatNumber(data.cashBalance || 0);
}

// ============================================================
// 5. تنسيق الأرقام
// ============================================================
function formatNumber(num) {
    return Number(num).toLocaleString('ar-EG', {
        minimumFractionDigits: 0,
        maximumFractionDigits: 0
    });
}

// ============================================================
// 6. عرض رسالة خطأ
// ============================================================
function showError(message) {
    const tbody = document.getElementById('inventoryBody');
    tbody.innerHTML = `
        <tr>
            <td colspan="5" style="text-align:center; padding:30px; color:#721c24; background:#f8d7da;">
                ⚠️ ${message}
                <br>
                <small>تأكد من تشغيل الخادم: python app.py</small>
            </td>
        </tr>
    `;
    
    if (window.monthlyProfitChart) {
        window.monthlyProfitChart.data.datasets[0].data = [0, 0, 0, 0, 0, 0];
        window.monthlyProfitChart.update();
    }
    if (window.expensesPieChart) {
        window.expensesPieChart.data.datasets[0].data = [0, 0, 0, 0];
        window.expensesPieChart.update();
    }
}

// ============================================================
// 7. عرض جدول المخزون مع التلوين الديناميكي
// ============================================================
function renderInventoryTable(inventory) {
    const tbody = document.getElementById('inventoryBody');
    tbody.innerHTML = '';
    
    if (!inventory || inventory.length === 0) {
        tbody.innerHTML = `<tr><td colspan="5" style="text-align:center;">لا توجد بيانات</td></tr>`;
        return;
    }
    
    inventory.forEach(item => {
        const status = getStatus(item.daysCoverage);
        const row = document.createElement('tr');
        row.innerHTML = `
            <td>${item.code || '-'}</td>
            <td>${item.name || '-'}</td>
            <td>${item.stock || 0}</td>
            <td>${item.daysCoverage ? item.daysCoverage.toFixed(1) + ' يوم' : '-'}</td>
            <td class="${status.className}">${status.label}</td>
        `;
        tbody.appendChild(row);
    });
}

// ============================================================
// 8. تحديد الحالة بناءً على أيام التغطية
// ============================================================
function getStatus(days) {
    if (!days || days === 999) return { label: '⚠️ بطيء / تحذير', className: 'status-slow' };
    if (days <= 30) return { label: '✅ ممتاز', className: 'status-excellent' };
    if (days <= 73) return { label: '🔵 متوسط', className: 'status-medium' };
    return { label: '⚠️ بطيء / تحذير', className: 'status-slow' };
}

// ============================================================
// 9. تحديث الرسوم البيانية
// ============================================================
function updateCharts(data) {
    if (window.monthlyProfitChart) {
        const monthlyData = data.monthlyProfit || [80000, 60000, 40000, 20000, 55000, 70000];
        window.monthlyProfitChart.data.datasets[0].data = monthlyData;
        window.monthlyProfitChart.update();
    }
    
    if (window.expensesPieChart) {
        const expensesData = data.expensesDistribution || [40, 30, 15, 15];
        window.expensesPieChart.data.datasets[0].data = expensesData;
        window.expensesPieChart.update();
    }
}

// ============================================================
// 10. الرسم البياني للأرباح الشهرية
// ============================================================
const ctxProfit = document.getElementById('monthlyProfitChart').getContext('2d');
window.monthlyProfitChart = new Chart(ctxProfit, {
    type: 'bar',
    data: {
        labels: ['يناير', 'فبراير', 'مارس', 'أبريل', 'مايو', 'يونيو'],
        datasets: [{
            label: 'الأرباح (جنيه)',
            data: [80000, 60000, 40000, 20000, 55000, 70000],
            backgroundColor: '#4a90d9',
            borderRadius: 8
        }]
    },
    options: {
        responsive: true,
        plugins: {
            legend: { display: false }
        }
    }
});

// ============================================================
// 11. الرسم البياني لتوزيع المصروفات
// ============================================================
const ctxPie = document.getElementById('expensesPieChart').getContext('2d');
window.expensesPieChart = new Chart(ctxPie, {
    type: 'pie',
    data: {
        labels: ['مشتريات', 'رواتب', 'إيجار', 'مصروفات أخرى'],
        datasets: [{
            data: [40, 30, 15, 15],
            backgroundColor: ['#ff6b6b', '#feca57', '#48dbfb', '#1dd1a1'],
            borderWidth: 1
        }]
    },
    options: {
        responsive: true,
        plugins: {
            legend: { position: 'bottom' }
        }
    }
});

// ============================================================
// 12. تشغيل التطبيق
// ============================================================
document.addEventListener('DOMContentLoaded', function() {
    fetchDashboardData();
    setInterval(fetchDashboardData, 30000);
});