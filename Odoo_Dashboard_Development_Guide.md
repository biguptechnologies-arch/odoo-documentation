# Odoo Dashboard Development & Role-Based Login Redirects
## Comprehensive Guide for Sales, CRM, and HR Dashboards

### Table of Contents
1. [Introduction](#introduction)
2. [Project Structure Setup](#project-structure-setup)
3. [Role-Based Login Redirect System](#role-based-login-redirect-system)
4. [Dashboard Components Development](#dashboard-components-development)
5. [Sales Dashboard Implementation](#sales-dashboard-implementation)
6. [CRM Dashboard Implementation](#crm-dashboard-implementation)
7. [HR Dashboard Implementation](#hr-dashboard-implementation)
8. [Security and Access Control](#security-and-access-control)
9. [Installation and Configuration](#installation-and-configuration)
10. [Troubleshooting](#troubleshooting)

---

## Introduction

This guide provides a comprehensive walkthrough for creating role-based dashboards in Odoo 19.0. It covers the development of specialized dashboards for Sales, CRM, and HR departments with automatic login redirects based on user roles.

### Key Features
- **Role-based login redirects**: Automatic navigation to relevant dashboards
- **Modular dashboard architecture**: Reusable components and services
- **Real-time data updates**: Live statistics and charts
- **Responsive design**: Mobile-friendly interface
- **Extensible framework**: Easy to add new dashboard items

### Prerequisites
- Odoo 19.0 development environment
- Basic knowledge of JavaScript/ES6
- Understanding of Owl framework
- Python backend development skills

---

## Project Structure Setup

### Module Structure
```
dashboard_system/
├── __manifest__.py
├── __init__.py
├── controllers/
│   ├── __init__.py
│   └── main.py
├── models/
│   ├── __init__.py
│   ├── res_users.py
│   └── dashboard_config.py
├── security/
│   ├── ir.model.access.csv
│   └── security.xml
├── static/
│   └── src/
│       ├── dashboard/
│       │   ├── dashboard_action.js
│       │   ├── dashboard.js
│       │   ├── dashboard.xml
│       │   ├── dashboard.scss
│       │   └── components/
│       │       ├── dashboard_item.js
│       │       ├── dashboard_item.xml
│       │       ├── number_card.js
│       │       ├── number_card.xml
│       │       ├── pie_chart.js
│       │       └── pie_chart.xml
│       ├── sales/
│       │   ├── sales_dashboard.js
│       │   ├── sales_dashboard.xml
│       │   └── sales_dashboard.scss
│       ├── crm/
│       │   ├── crm_dashboard.js
│       │   ├── crm_dashboard.xml
│       │   └── crm_dashboard.scss
│       ├── hr/
│       │   ├── hr_dashboard.js
│       │   ├── hr_dashboard.xml
│       │   └── hr_dashboard.scss
│       └── services/
│           ├── dashboard_service.js
│           ├── sales_service.js
│           ├── crm_service.js
│           └── hr_service.js
├── views/
│   ├── dashboard_menus.xml
│   ├── dashboard_actions.xml
│   └── res_users_views.xml
└── data/
    ├── dashboard_data.xml
    └── user_groups.xml
```

---

## Role-Based Login Redirect System

### Backend Implementation

#### 1. User Model Extension (`models/res_users.py`)
```python
from odoo import models, fields, api
from odoo.http import request

class ResUsers(models.Model):
    _inherit = 'res.users'

    dashboard_preference = fields.Selection([
        ('sales', 'Sales Dashboard'),
        ('crm', 'CRM Dashboard'),
        ('hr', 'HR Dashboard'),
        ('default', 'Default Dashboard')
    ], string='Default Dashboard', default='default')

    def _get_dashboard_action(self):
        """Determine which dashboard to redirect to based on user groups"""
        self.ensure_one()
        
        # Check user groups and return appropriate dashboard action
        if self.has_group('sales_team.group_sale_manager'):
            return 'dashboard_system.action_sales_dashboard'
        elif self.has_group('sales_team.group_sale_salesman'):
            return 'dashboard_system.action_sales_dashboard'
        elif self.has_group('crm.group_use_lead'):
            return 'dashboard_system.action_crm_dashboard'
        elif self.has_group('hr.group_hr_manager'):
            return 'dashboard_system.action_hr_dashboard'
        elif self.has_group('hr.group_hr_user'):
            return 'dashboard_system.action_hr_dashboard'
        else:
            return 'dashboard_system.action_default_dashboard'

    @api.model
    def get_user_dashboard_config(self):
        """Return dashboard configuration for current user"""
        user = self.env.user
        return {
            'dashboard_action': user._get_dashboard_action(),
            'dashboard_preference': user.dashboard_preference,
            'user_groups': [group.name for group in user.groups_id],
            'has_sales_access': user.has_group('sales_team.group_sale_salesman'),
            'has_crm_access': user.has_group('crm.group_use_lead'),
            'has_hr_access': user.has_group('hr.group_hr_user'),
        }
```

#### 2. Login Redirect Controller (`controllers/main.py`)
```python
from odoo import http
from odoo.http import request
from odoo.addons.web.controllers.main import Home
import json

class DashboardHome(Home):
    
    @http.route('/web/login', type='http', auth="none", methods=['GET', 'POST'], csrf=False)
    def web_login(self, redirect=None, **kw):
        """Override login to redirect to appropriate dashboard"""
        response = super().web_login(redirect=redirect, **kw)
        
        if request.httprequest.method == 'POST' and request.uid:
            # User successfully logged in
            user = request.env.user
            dashboard_action = user._get_dashboard_action()
            
            if dashboard_action and not redirect:
                # Redirect to user's dashboard
                redirect_url = f'/web#action={dashboard_action}'
                return request.redirect(redirect_url)
        
        return response

class DashboardController(http.Controller):
    
    @http.route('/dashboard/statistics', type='json', auth='user')
    def get_dashboard_statistics(self):
        """Return general dashboard statistics"""
        return {
            'orders_count': self._get_orders_count(),
            'revenue': self._get_revenue(),
            'active_users': self._get_active_users(),
            'system_health': self._get_system_health()
        }
    
    @http.route('/dashboard/sales/statistics', type='json', auth='user')
    def get_sales_statistics(self):
        """Return sales-specific statistics"""
        SaleOrder = request.env['sale.order']
        domain = [('state', 'in', ['sale', 'done'])]
        
        return {
            'total_sales': SaleOrder.search_count(domain),
            'monthly_revenue': self._get_monthly_sales_revenue(),
            'top_products': self._get_top_selling_products(),
            'sales_pipeline': self._get_sales_pipeline(),
            'team_performance': self._get_sales_team_performance()
        }
    
    @http.route('/dashboard/crm/statistics', type='json', auth='user')
    def get_crm_statistics(self):
        """Return CRM-specific statistics"""
        Lead = request.env['crm.lead']
        
        return {
            'leads_count': Lead.search_count([]),
            'opportunities_count': Lead.search_count([('type', '=', 'opportunity')]),
            'conversion_rate': self._get_conversion_rate(),
            'pipeline_value': self._get_pipeline_value(),
            'activity_summary': self._get_activity_summary()
        }
    
    @http.route('/dashboard/hr/statistics', type='json', auth='user')
    def get_hr_statistics(self):
        """Return HR-specific statistics"""
        Employee = request.env['hr.employee']
        
        return {
            'employee_count': Employee.search_count([]),
            'attendance_summary': self._get_attendance_summary(),
            'leave_requests': self._get_leave_requests(),
            'recruitment_stats': self._get_recruitment_stats(),
            'performance_metrics': self._get_performance_metrics()
        }
    
    def _get_orders_count(self):
        """Get total orders count"""
        return request.env['sale.order'].search_count([])
    
    def _get_revenue(self):
        """Get total revenue"""
        orders = request.env['sale.order'].search([
            ('state', 'in', ['sale', 'done'])
        ])
        return sum(orders.mapped('amount_total'))
    
    def _get_monthly_sales_revenue(self):
        """Get monthly sales revenue data"""
        # Implementation for monthly revenue calculation
        return []
    
    def _get_top_selling_products(self):
        """Get top selling products"""
        # Implementation for top products
        return []
    
    # Add more helper methods as needed...
```

#### 3. Dashboard Configuration Model (`models/dashboard_config.py`)
```python
from odoo import models, fields, api

class DashboardConfig(models.Model):
    _name = 'dashboard.config'
    _description = 'Dashboard Configuration'

    name = fields.Char('Dashboard Name', required=True)
    user_id = fields.Many2one('res.users', 'User', required=True)
    dashboard_type = fields.Selection([
        ('sales', 'Sales'),
        ('crm', 'CRM'),
        ('hr', 'HR'),
        ('custom', 'Custom')
    ], 'Dashboard Type', required=True)
    
    widget_config = fields.Text('Widget Configuration', 
                               help='JSON configuration for dashboard widgets')
    is_active = fields.Boolean('Active', default=True)
    
    @api.model
    def get_user_dashboard_widgets(self, dashboard_type):
        """Get configured widgets for user dashboard"""
        config = self.search([
            ('user_id', '=', self.env.user.id),
            ('dashboard_type', '=', dashboard_type),
            ('is_active', '=', True)
        ], limit=1)
        
        if config and config.widget_config:
            import json
            return json.loads(config.widget_config)
        
        # Return default configuration
        return self._get_default_widgets(dashboard_type)
    
    def _get_default_widgets(self, dashboard_type):
        """Return default widget configuration for dashboard type"""
        defaults = {
            'sales': [
                {'id': 'sales_revenue', 'type': 'number', 'size': 1},
                {'id': 'monthly_sales', 'type': 'chart', 'size': 2},
                {'id': 'top_products', 'type': 'list', 'size': 1}
            ],
            'crm': [
                {'id': 'leads_count', 'type': 'number', 'size': 1},
                {'id': 'pipeline_chart', 'type': 'chart', 'size': 2},
                {'id': 'activities', 'type': 'list', 'size': 1}
            ],
            'hr': [
                {'id': 'employee_count', 'type': 'number', 'size': 1},
                {'id': 'attendance_chart', 'type': 'chart', 'size': 2},
                {'id': 'leave_requests', 'type': 'list', 'size': 1}
            ]
        }
        return defaults.get(dashboard_type, [])
```

---

## Dashboard Components Development

### 1. Base Dashboard Action (`static/src/dashboard/dashboard_action.js`)
```javascript
/** @odoo-module **/

import { Component } from "@odoo/owl";
import { LazyComponent } from "@web/core/assets";
import { registry } from "@web/core/registry";

export class DashboardActionLoader extends Component {
    static components = { LazyComponent };
    static template = "dashboard_system.DashboardActionLoader";
}

registry.category("actions").add("dashboard_system.dashboard_action", DashboardActionLoader);
```

### 2. Base Dashboard Component (`static/src/dashboard/dashboard.js`)
```javascript
/** @odoo-module **/

import { Component, onWillStart, useState, onMounted } from "@odoo/owl";
import { Layout } from "@web/search/layout";
import { useService } from "@web/core/utils/hooks";
import { DashboardItem } from "./components/dashboard_item";
import { registry } from "@web/core/registry";

export class Dashboard extends Component {
    static template = "dashboard_system.Dashboard";
    static components = { Layout, DashboardItem };

    setup() {
        this.action = useService("action");
        this.dashboardService = useService("dashboard.statistics");
        this.state = useState({
            statistics: {},
            items: [],
            isLoading: true
        });

        onWillStart(async () => {
            await this.loadDashboardData();
        });
    }

    async loadDashboardData() {
        this.state.isLoading = true;
        try {
            const data = await this.dashboardService.loadStatistics();
            this.state.statistics = data;
            this.state.items = this.getDashboardItems();
        } catch (error) {
            console.error('Error loading dashboard data:', error);
        } finally {
            this.state.isLoading = false;
        }
    }

    getDashboardItems() {
        // Override in specific dashboard implementations
        return [];
    }

    openCustomers() {
        this.action.doAction("base.action_partner_form");
    }

    openSettings() {
        this.action.doAction("base_setup.action_general_configuration");
    }

    async refreshDashboard() {
        await this.loadDashboardData();
    }
}

registry.category("lazy_components").add("Dashboard", Dashboard);
```

### 3. Dashboard Item Component (`static/src/dashboard/components/dashboard_item.js`)
```javascript
/** @odoo-module **/

import { Component } from "@odoo/owl";

export class DashboardItem extends Component {
    static template = "dashboard_system.DashboardItem";
    static props = {
        size: { type: Number, optional: true },
        slots: { type: Object, optional: true }
    };

    get containerStyle() {
        const size = this.props.size || 1;
        return `width: ${18 * size}rem; min-height: 200px;`;
    }
}
```

### 4. Number Card Component (`static/src/dashboard/components/number_card.js`)
```javascript
/** @odoo-module **/

import { Component } from "@odoo/owl";

export class NumberCard extends Component {
    static template = "dashboard_system.NumberCard";
    static props = {
        title: String,
        value: [String, Number],
        subtitle: { type: String, optional: true },
        icon: { type: String, optional: true },
        color: { type: String, optional: true }
    };

    get formattedValue() {
        const value = this.props.value;
        if (typeof value === 'number') {
            return value.toLocaleString();
        }
        return value;
    }
}
```

### 5. Pie Chart Component (`static/src/dashboard/components/pie_chart.js`)
```javascript
/** @odoo-module **/

import { Component, onMounted, onWillUnmount, useRef } from "@odoo/owl";
import { loadJS } from "@web/core/assets";

export class PieChart extends Component {
    static template = "dashboard_system.PieChart";
    static props = {
        data: Object,
        title: { type: String, optional: true }
    };

    setup() {
        this.canvasRef = useRef("canvas");
        this.chart = null;

        onMounted(async () => {
            await loadJS("/web/static/lib/Chart/Chart.js");
            this.renderChart();
        });

        onWillUnmount(() => {
            if (this.chart) {
                this.chart.destroy();
            }
        });
    }

    renderChart() {
        const ctx = this.canvasRef.el.getContext('2d');
        const data = this.props.data;

        this.chart = new Chart(ctx, {
            type: 'pie',
            data: {
                labels: data.labels,
                datasets: [{
                    data: data.values,
                    backgroundColor: [
                        '#FF6384',
                        '#36A2EB',
                        '#FFCE56',
                        '#4BC0C0',
                        '#9966FF'
                    ]
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        position: 'bottom'
                    }
                }
            }
        });
    }
}
```

---

## Sales Dashboard Implementation

### 1. Sales Dashboard Component (`static/src/sales/sales_dashboard.js`)
```javascript
/** @odoo-module **/

import { Dashboard } from "../dashboard/dashboard";
import { NumberCard } from "../dashboard/components/number_card";
import { PieChart } from "../dashboard/components/pie_chart";
import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";

export class SalesDashboard extends Dashboard {
    static template = "dashboard_system.SalesDashboard";
    static components = { 
        ...Dashboard.components,
        NumberCard,
        PieChart 
    };

    setup() {
        super.setup();
        this.salesService = useService("sales.statistics");
    }

    async loadDashboardData() {
        this.state.isLoading = true;
        try {
            const data = await this.salesService.loadStatistics();
            this.state.statistics = data;
            this.state.items = this.getSalesDashboardItems();
        } catch (error) {
            console.error('Error loading sales dashboard data:', error);
        } finally {
            this.state.isLoading = false;
        }
    }

    getSalesDashboardItems() {
        const stats = this.state.statistics;
        return [
            {
                id: 'total_revenue',
                component: 'NumberCard',
                props: {
                    title: 'Total Revenue',
                    value: stats.total_revenue || 0,
                    icon: 'fa-money',
                    color: 'success'
                },
                size: 1
            },
            {
                id: 'monthly_sales',
                component: 'NumberCard',
                props: {
                    title: 'Monthly Sales',
                    value: stats.monthly_sales || 0,
                    icon: 'fa-chart-line',
                    color: 'primary'
                },
                size: 1
            },
            {
                id: 'pending_orders',
                component: 'NumberCard',
                props: {
                    title: 'Pending Orders',
                    value: stats.pending_orders || 0,
                    icon: 'fa-clock',
                    color: 'warning'
                },
                size: 1
            },
            {
                id: 'top_products_chart',
                component: 'PieChart',
                props: {
                    title: 'Top Products',
                    data: stats.top_products_data || { labels: [], values: [] }
                },
                size: 2
            }
        ];
    }

    openSalesOrders() {
        this.action.doAction("sale.action_orders");
    }

    openQuotations() {
        this.action.doAction("sale.action_quotations_with_onboarding");
    }

    openProducts() {
        this.action.doAction("product.product_template_action_all");
    }

    openCustomers() {
        this.action.doAction({
            type: 'ir.actions.act_window',
            name: 'Customers',
            res_model: 'res.partner',
            views: [[false, 'kanban'], [false, 'list'], [false, 'form']],
            domain: [['is_company', '=', true], ['customer_rank', '>', 0]],
            context: {'default_is_company': true, 'default_customer_rank': 1}
        });
    }
}

registry.category("lazy_components").add("SalesDashboard", SalesDashboard);
```

### 2. Sales Service (`static/src/services/sales_service.js`)
```javascript
/** @odoo-module **/

import { registry } from "@web/core/registry";
import { rpc } from "@web/core/network/rpc";
import { memoize } from "@web/core/utils/functions";
import { reactive } from "@odoo/owl";

const salesService = {
    dependencies: [],
    
    start(env) {
        let statistics = reactive({});
        
        const loadStatistics = memoize(async () => {
            const data = await rpc("/dashboard/sales/statistics");
            Object.assign(statistics, data);
            return statistics;
        });

        // Auto-refresh every 10 minutes
        setInterval(async () => {
            loadStatistics.clear();
            await loadStatistics();
        }, 10 * 60 * 1000);

        return {
            loadStatistics,
            get statistics() {
                return statistics;
            }
        };
    }
};

registry.category("services").add("sales.statistics", salesService);
```

---

## CRM Dashboard Implementation

### 1. CRM Dashboard Component (`static/src/crm/crm_dashboard.js`)
```javascript
/** @odoo-module **/

import { Dashboard } from "../dashboard/dashboard";
import { NumberCard } from "../dashboard/components/number_card";
import { PieChart } from "../dashboard/components/pie_chart";
import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";

export class CRMDashboard extends Dashboard {
    static template = "dashboard_system.CRMDashboard";
    static components = { 
        ...Dashboard.components,
        NumberCard,
        PieChart 
    };

    setup() {
        super.setup();
        this.crmService = useService("crm.statistics");
    }

    async loadDashboardData() {
        this.state.isLoading = true;
        try {
            const data = await this.crmService.loadStatistics();
            this.state.statistics = data;
            this.state.items = this.getCRMDashboardItems();
        } catch (error) {
            console.error('Error loading CRM dashboard data:', error);
        } finally {
            this.state.isLoading = false;
        }
    }

    getCRMDashboardItems() {
        const stats = this.state.statistics;
        return [
            {
                id: 'leads_count',
                component: 'NumberCard',
                props: {
                    title: 'Total Leads',
                    value: stats.leads_count || 0,
                    icon: 'fa-users',
                    color: 'info'
                },
                size: 1
            },
            {
                id: 'opportunities_count',
                component: 'NumberCard',
                props: {
                    title: 'Opportunities',
                    value: stats.opportunities_count || 0,
                    icon: 'fa-star',
                    color: 'success'
                },
                size: 1
            },
            {
                id: 'pipeline_value',
                component: 'NumberCard',
                props: {
                    title: 'Pipeline Value',
                    value: stats.pipeline_value || 0,
                    icon: 'fa-money-bill',
                    color: 'primary'
                },
                size: 1
            },
            {
                id: 'conversion_rate',
                component: 'NumberCard',
                props: {
                    title: 'Conversion Rate',
                    value: `${stats.conversion_rate || 0}%`,
                    icon: 'fa-percentage',
                    color: 'warning'
                },
                size: 1
            },
            {
                id: 'pipeline_stages_chart',
                component: 'PieChart',
                props: {
                    title: 'Pipeline by Stage',
                    data: stats.pipeline_stages_data || { labels: [], values: [] }
                },
                size: 2
            }
        ];
    }

    openLeads() {
        this.action.doAction("crm.crm_lead_all_leads");
    }

    openOpportunities() {
        this.action.doAction("crm.crm_lead_opportunities");
    }

    openActivities() {
        this.action.doAction("mail.mail_activity_action");
    }

    createLead() {
        this.action.doAction({
            type: 'ir.actions.act_window',
            name: 'New Lead',
            res_model: 'crm.lead',
            views: [[false, 'form']],
            target: 'new',
            context: {'default_type': 'lead'}
        });
    }
}

registry.category("lazy_components").add("CRMDashboard", CRMDashboard);
```

### 2. CRM Service (`static/src/services/crm_service.js`)
```javascript
/** @odoo-module **/

import { registry } from "@web/core/registry";
import { rpc } from "@web/core/network/rpc";
import { memoize } from "@web/core/utils/functions";
import { reactive } from "@odoo/owl";

const crmService = {
    dependencies: [],
    
    start(env) {
        let statistics = reactive({});
        
        const loadStatistics = memoize(async () => {
            const data = await rpc("/dashboard/crm/statistics");
            Object.assign(statistics, data);
            return statistics;
        });

        // Auto-refresh every 10 minutes
        setInterval(async () => {
            loadStatistics.clear();
            await loadStatistics();
        }, 10 * 60 * 1000);

        return {
            loadStatistics,
            get statistics() {
                return statistics;
            }
        };
    }
};

registry.category("services").add("crm.statistics", crmService);
```

---

## HR Dashboard Implementation

### 1. HR Dashboard Component (`static/src/hr/hr_dashboard.js`)
```javascript
/** @odoo-module **/

import { Dashboard } from "../dashboard/dashboard";
import { NumberCard } from "../dashboard/components/number_card";
import { PieChart } from "../dashboard/components/pie_chart";
import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";

export class HRDashboard extends Dashboard {
    static template = "dashboard_system.HRDashboard";
    static components = { 
        ...Dashboard.components,
        NumberCard,
        PieChart 
    };

    setup() {
        super.setup();
        this.hrService = useService("hr.statistics");
    }

    async loadDashboardData() {
        this.state.isLoading = true;
        try {
            const data = await this.hrService.loadStatistics();
            this.state.statistics = data;
            this.state.items = this.getHRDashboardItems();
        } catch (error) {
            console.error('Error loading HR dashboard data:', error);
        } finally {
            this.state.isLoading = false;
        }
    }

    getHRDashboardItems() {
        const stats = this.state.statistics;
        return [
            {
                id: 'employee_count',
                component: 'NumberCard',
                props: {
                    title: 'Total Employees',
                    value: stats.employee_count || 0,
                    icon: 'fa-users',
                    color: 'primary'
                },
                size: 1
            },
            {
                id: 'present_today',
                component: 'NumberCard',
                props: {
                    title: 'Present Today',
                    value: stats.present_today || 0,
                    icon: 'fa-check-circle',
                    color: 'success'
                },
                size: 1
            },
            {
                id: 'on_leave',
                component: 'NumberCard',
                props: {
                    title: 'On Leave',
                    value: stats.on_leave || 0,
                    icon: 'fa-plane',
                    color: 'warning'
                },
                size: 1
            },
            {
                id: 'pending_requests',
                component: 'NumberCard',
                props: {
                    title: 'Pending Requests',
                    value: stats.pending_requests || 0,
                    icon: 'fa-clock',
                    color: 'info'
                },
                size: 1
            },
            {
                id: 'department_chart',
                component: 'PieChart',
                props: {
                    title: 'Employees by Department',
                    data: stats.department_data || { labels: [], values: [] }
                },
                size: 2
            }
        ];
    }

    openEmployees() {
        this.action.doAction("hr.open_view_employee_list_my");
    }

    openAttendance() {
        this.action.doAction("hr_attendance.hr_attendance_action");
    }

    openLeaves() {
        this.action.doAction("hr_holidays.open_ask_holidays");
    }

    openRecruitment() {
        this.action.doAction("hr_recruitment.hr_job_action");
    }
}

registry.category("lazy_components").add("HRDashboard", HRDashboard);
```

### 2. HR Service (`static/src/services/hr_service.js`)
```javascript
/** @odoo-module **/

import { registry } from "@web/core/registry";
import { rpc } from "@web/core/network/rpc";
import { memoize } from "@web/core/utils/functions";
import { reactive } from "@odoo/owl";

const hrService = {
    dependencies: [],
    
    start(env) {
        let statistics = reactive({});
        
        const loadStatistics = memoize(async () => {
            const data = await rpc("/dashboard/hr/statistics");
            Object.assign(statistics, data);
            return statistics;
        });

        // Auto-refresh every 10 minutes
        setInterval(async () => {
            loadStatistics.clear();
            await loadStatistics();
        }, 10 * 60 * 1000);

        return {
            loadStatistics,
            get statistics() {
                return statistics;
            }
        };
    }
};

registry.category("services").add("hr.statistics", hrService);
```

---

## XML Templates

### 1. Dashboard Action Loader Template (`static/src/dashboard/dashboard_action.xml`)
```xml
<?xml version="1.0" encoding="UTF-8"?>
<templates xml:space="preserve">
    <t t-name="dashboard_system.DashboardActionLoader">
        <LazyComponent 
            bundle="'dashboard_system.dashboard_assets'"
            Component="'Dashboard'" />
    </t>
</templates>
```

### 2. Base Dashboard Template (`static/src/dashboard/dashboard.xml`)
```xml
<?xml version="1.0" encoding="UTF-8"?>
<templates xml:space="preserve">
    <t t-name="dashboard_system.Dashboard">
        <Layout className="'o_dashboard h-100'" display="{ controlPanel: {} }">
            <t t-set-slot="control-panel-additional-actions">
                <button class="btn btn-primary" t-on-click="openCustomers">
                    <i class="fa fa-users"/> Customers
                </button>
                <button class="btn btn-secondary ms-2" t-on-click="refreshDashboard">
                    <i class="fa fa-refresh"/> Refresh
                </button>
            </t>
            
            <div class="o_dashboard_content p-3">
                <div t-if="state.isLoading" class="text-center p-5">
                    <i class="fa fa-spinner fa-spin fa-3x"/>
                    <p class="mt-3">Loading dashboard...</p>
                </div>
                
                <div t-else="" class="dashboard-grid">
                    <t t-foreach="state.items" t-as="item" t-key="item.id">
                        <DashboardItem t-props="{ size: item.size || 1 }">
                            <t t-component="item.component" t-props="item.props"/>
                        </DashboardItem>
                    </t>
                </div>
            </div>
        </Layout>
    </t>

    <t t-name="dashboard_system.DashboardItem">
        <div class="dashboard-item card" t-att-style="containerStyle">
            <div class="card-body">
                <t t-slot="default"/>
            </div>
        </div>
    </t>

    <t t-name="dashboard_system.NumberCard">
        <div class="number-card text-center">
            <div t-if="props.icon" class="number-card-icon mb-2">
                <i t-att-class="'fa ' + props.icon + ' fa-2x text-' + (props.color || 'primary')"/>
            </div>
            <h3 class="number-card-value mb-1" t-esc="formattedValue"/>
            <p class="number-card-title mb-0" t-esc="props.title"/>
            <small t-if="props.subtitle" class="text-muted" t-esc="props.subtitle"/>
        </div>
    </t>

    <t t-name="dashboard_system.PieChart">
        <div class="pie-chart">
            <h5 t-if="props.title" class="chart-title text-center mb-3" t-esc="props.title"/>
            <div class="chart-container" style="position: relative; height: 300px;">
                <canvas t-ref="canvas"/>
            </div>
        </div>
    </t>
</templates>
```

### 3. Sales Dashboard Template (`static/src/sales/sales_dashboard.xml`)
```xml
<?xml version="1.0" encoding="UTF-8"?>
<templates xml:space="preserve">
    <t t-name="dashboard_system.SalesDashboard" t-inherit="dashboard_system.Dashboard">
        <xpath expr="//t[@t-set-slot='control-panel-additional-actions']" position="replace">
            <t t-set-slot="control-panel-additional-actions">
                <button class="btn btn-primary" t-on-click="openSalesOrders">
                    <i class="fa fa-shopping-cart"/> Sales Orders
                </button>
                <button class="btn btn-info ms-2" t-on-click="openQuotations">
                    <i class="fa fa-file-text"/> Quotations
                </button>
                <button class="btn btn-success ms-2" t-on-click="openProducts">
                    <i class="fa fa-cube"/> Products
                </button>
                <button class="btn btn-secondary ms-2" t-on-click="refreshDashboard">
                    <i class="fa fa-refresh"/> Refresh
                </button>
            </t>
        </xpath>
    </t>
</templates>
```

### 4. CRM Dashboard Template (`static/src/crm/crm_dashboard.xml`)
```xml
<?xml version="1.0" encoding="UTF-8"?>
<templates xml:space="preserve">
    <t t-name="dashboard_system.CRMDashboard" t-inherit="dashboard_system.Dashboard">
        <xpath expr="//t[@t-set-slot='control-panel-additional-actions']" position="replace">
            <t t-set-slot="control-panel-additional-actions">
                <button class="btn btn-primary" t-on-click="openLeads">
                    <i class="fa fa-users"/> Leads
                </button>
                <button class="btn btn-success ms-2" t-on-click="openOpportunities">
                    <i class="fa fa-star"/> Opportunities
                </button>
                <button class="btn btn-info ms-2" t-on-click="createLead">
                    <i class="fa fa-plus"/> New Lead
                </button>
                <button class="btn btn-secondary ms-2" t-on-click="refreshDashboard">
                    <i class="fa fa-refresh"/> Refresh
                </button>
            </t>
        </xpath>
    </t>
</templates>
```

### 5. HR Dashboard Template (`static/src/hr/hr_dashboard.xml`)
```xml
<?xml version="1.0" encoding="UTF-8"?>
<templates xml:space="preserve">
    <t t-name="dashboard_system.HRDashboard" t-inherit="dashboard_system.Dashboard">
        <xpath expr="//t[@t-set-slot='control-panel-additional-actions']" position="replace">
            <t t-set-slot="control-panel-additional-actions">
                <button class="btn btn-primary" t-on-click="openEmployees">
                    <i class="fa fa-users"/> Employees
                </button>
                <button class="btn btn-info ms-2" t-on-click="openAttendance">
                    <i class="fa fa-clock-o"/> Attendance
                </button>
                <button class="btn btn-warning ms-2" t-on-click="openLeaves">
                    <i class="fa fa-plane"/> Leaves
                </button>
                <button class="btn btn-secondary ms-2" t-on-click="refreshDashboard">
                    <i class="fa fa-refresh"/> Refresh
                </button>
            </t>
        </xpath>
    </t>
</templates>
```

---

## CSS Styles

### 1. Dashboard Styles (`static/src/dashboard/dashboard.scss`)
```scss
.o_dashboard {
    background-color: #f8f9fa;
    
    .dashboard-grid {
        display: flex;
        flex-wrap: wrap;
        gap: 1rem;
        
        .dashboard-item {
            margin-bottom: 1rem;
            border: 1px solid #dee2e6;
            border-radius: 0.375rem;
            box-shadow: 0 0.125rem 0.25rem rgba(0, 0, 0, 0.075);
            transition: all 0.2s ease-in-out;
            
            &:hover {
                box-shadow: 0 0.5rem 1rem rgba(0, 0, 0, 0.15);
                transform: translateY(-2px);
            }
        }
    }
    
    .number-card {
        .number-card-icon {
            i {
                opacity: 0.8;
            }
        }
        
        .number-card-value {
            font-size: 2.5rem;
            font-weight: 600;
            margin: 0.5rem 0;
        }
        
        .number-card-title {
            font-weight: 500;
            color: #6c757d;
        }
    }
    
    .chart-container {
        canvas {
            max-height: 300px !important;
        }
    }
}

// Responsive design
@media (max-width: 768px) {
    .o_dashboard {
        .dashboard-grid {
            .dashboard-item {
                width: 100% !important;
                min-width: 100% !important;
            }
        }
    }
}
```

### 2. Sales Dashboard Styles (`static/src/sales/sales_dashboard.scss`)
```scss
.sales-dashboard {
    .sales-revenue-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        
        .number-card-value {
            color: white;
        }
    }
    
    .sales-chart-container {
        .chart-title {
            color: #495057;
            font-weight: 600;
        }
    }
}
```

---

## Manifest and Configuration Files

### 1. Module Manifest (`__manifest__.py`)
```python
{
    'name': 'Dashboard System with Role-based Redirects',
    'version': '19.0.1.0.0',
    'category': 'Extra Tools',
    'summary': 'Role-based dashboards for Sales, CRM, and HR',
    'description': """
        This module provides role-based dashboard system with automatic login redirects.
        Features:
        - Sales Dashboard for sales teams
        - CRM Dashboard for lead management
        - HR Dashboard for human resources
        - Automatic redirect based on user groups
        - Real-time statistics and charts
        - Responsive and mobile-friendly design
    """,
    'author': 'Your Company',
    'website': 'https://www.yourcompany.com',
    'depends': [
        'base',
        'web',
        'sale',
        'crm',
        'hr',
        'hr_attendance',
        'hr_holidays',
    ],
    'data': [
        'security/ir.model.access.csv',
        'security/security.xml',
        'data/user_groups.xml',
        'views/dashboard_actions.xml',
        'views/dashboard_menus.xml',
        'views/res_users_views.xml',
    ],
    'assets': {
        'web.assets_backend': [
            'dashboard_system/static/src/dashboard/dashboard_action.js',
            'dashboard_system/static/src/services/*.js',
        ],
        'dashboard_system.dashboard_assets': [
            'dashboard_system/static/src/dashboard/*.js',
            'dashboard_system/static/src/dashboard/*.xml',
            'dashboard_system/static/src/dashboard/*.scss',
            'dashboard_system/static/src/dashboard/components/*.js',
            'dashboard_system/static/src/dashboard/components/*.xml',
            'dashboard_system/static/src/sales/*.js',
            'dashboard_system/static/src/sales/*.xml',
            'dashboard_system/static/src/sales/*.scss',
            'dashboard_system/static/src/crm/*.js',
            'dashboard_system/static/src/crm/*.xml',
            'dashboard_system/static/src/crm/*.scss',
            'dashboard_system/static/src/hr/*.js',
            'dashboard_system/static/src/hr/*.xml',
            'dashboard_system/static/src/hr/*.scss',
        ],
    },
    'installable': True,
    'application': True,
    'auto_install': False,
    'license': 'LGPL-3',
}
```

### 2. Dashboard Actions (`views/dashboard_actions.xml`)
```xml
<?xml version="1.0" encoding="utf-8"?>
<odoo>
    <data>
        <!-- Sales Dashboard Action -->
        <record id="action_sales_dashboard" model="ir.actions.client">
            <field name="name">Sales Dashboard</field>
            <field name="tag">dashboard_system.sales_dashboard_action</field>
        </record>

        <!-- CRM Dashboard Action -->
        <record id="action_crm_dashboard" model="ir.actions.client">
            <field name="name">CRM Dashboard</field>
            <field name="tag">dashboard_system.crm_dashboard_action</field>
        </record>

        <!-- HR Dashboard Action -->
        <record id="action_hr_dashboard" model="ir.actions.client">
            <field name="name">HR Dashboard</field>
            <field name="tag">dashboard_system.hr_dashboard_action</field>
        </record>

        <!-- Default Dashboard Action -->
        <record id="action_default_dashboard" model="ir.actions.client">
            <field name="name">Dashboard</field>
            <field name="tag">dashboard_system.dashboard_action</field>
        </record>
    </data>
</odoo>
```

### 3. Dashboard Menus (`views/dashboard_menus.xml`)
```xml
<?xml version="1.0" encoding="utf-8"?>
<odoo>
    <data>
        <!-- Main Dashboard Menu -->
        <menuitem id="menu_dashboard_main" 
                  name="Dashboards" 
                  sequence="1"/>

        <!-- Sales Dashboard Menu -->
        <menuitem id="menu_sales_dashboard"
                  name="Sales Dashboard"
                  parent="menu_dashboard_main"
                  action="action_sales_dashboard"
                  groups="sales_team.group_sale_salesman"
                  sequence="10"/>

        <!-- CRM Dashboard Menu -->
        <menuitem id="menu_crm_dashboard"
                  name="CRM Dashboard"
                  parent="menu_dashboard_main"
                  action="action_crm_dashboard"
                  groups="crm.group_use_lead"
                  sequence="20"/>

        <!-- HR Dashboard Menu -->
        <menuitem id="menu_hr_dashboard"
                  name="HR Dashboard"
                  parent="menu_dashboard_main"
                  action="action_hr_dashboard"
                  groups="hr.group_hr_user"
                  sequence="30"/>
    </data>
</odoo>
```

### 4. Security Configuration (`security/ir.model.access.csv`)
```csv
id,name,model_id:id,group_id:id,perm_read,perm_write,perm_create,perm_unlink
access_dashboard_config_user,dashboard.config.user,model_dashboard_config,base.group_user,1,1,1,0
access_dashboard_config_admin,dashboard.config.admin,model_dashboard_config,base.group_system,1,1,1,1
```

### 5. Security Rules (`security/security.xml`)
```xml
<?xml version="1.0" encoding="utf-8"?>
<odoo>
    <data>
        <!-- Dashboard Configuration Security Rule -->
        <record id="dashboard_config_rule" model="ir.rule">
            <field name="name">Dashboard Config: User Own Records</field>
            <field name="model_id" ref="model_dashboard_config"/>
            <field name="domain_force">[('user_id', '=', user.id)]</field>
            <field name="groups" eval="[(4, ref('base.group_user'))]"/>
        </record>
    </data>
</odoo>
```

---

## Installation and Configuration

### 1. Installation Steps

1. **Copy the module** to your Odoo addons directory:
   ```bash
   cp -r dashboard_system /path/to/odoo/addons/
   ```

2. **Update the addons list**:
   ```bash
   ./odoo-bin -d your_database -u all --stop-after-init
   ```

3. **Install the module** via Odoo interface:
   - Go to Apps menu
   - Search for "Dashboard System"
   - Click Install

4. **Configure user groups**:
   - Assign users to appropriate groups (Sales, CRM, HR)
   - Set default dashboard preferences for users

### 2. Configuration Steps

1. **Set up user groups** in Settings > Users & Companies > Groups:
   - Sales Team / User
   - Sales Team / Manager
   - CRM / User
   - HR / Employee
   - HR / Officer

2. **Configure dashboard preferences** for each user:
   - Go to Settings > Users & Companies > Users
   - Edit user and set "Default Dashboard" field

3. **Test login redirects**:
   - Login with different user roles
   - Verify automatic redirect to appropriate dashboard

### 3. Customization Options

1. **Add new dashboard widgets**:
   ```javascript
   // Register new widget in appropriate dashboard_items.js
   registry.category("dashboard_items").add("my_custom_widget", {
       id: "custom_widget",
       Component: MyCustomWidget,
       size: 2,
       props: (data) => ({ title: "Custom Data", value: data.custom_value })
   });
   ```

2. **Modify dashboard layouts**:
   - Edit SCSS files for styling
   - Update XML templates for structure
   - Add new chart types or components

3. **Extend with additional modules**:
   - Create dependent modules for specific features
   - Add integration with third-party services
   - Implement advanced analytics

---

## Troubleshooting

### Common Issues and Solutions

1. **Dashboard not loading**:
   - Check browser console for JavaScript errors
   - Verify all required dependencies are installed
   - Ensure proper asset bundle configuration

2. **Login redirect not working**:
   - Verify user group assignments
   - Check controller route configuration
   - Debug `_get_dashboard_action()` method

3. **Statistics not updating**:
   - Check RPC route accessibility
   - Verify database permissions
   - Debug service memoization

4. **Charts not displaying**:
   - Ensure Chart.js is properly loaded
   - Check canvas element rendering
   - Verify chart data format

5. **Permission errors**:
   - Review security rules and access rights
   - Check user group memberships
   - Verify model access permissions

### Debug Mode

Enable debug mode for detailed error information:
```bash
./odoo-bin -d your_database --dev=all
```

### Log Configuration

Add logging for dashboard components:
```python
import logging
_logger = logging.getLogger(__name__)

# In your methods:
_logger.info("Dashboard statistics loaded: %s", statistics)
_logger.debug("User dashboard action: %s", action_id)
```

---

## Conclusion

This comprehensive guide provides everything needed to implement role-based dashboards in Odoo 19.0. The modular architecture allows for easy customization and extension, while the automatic login redirect system ensures users are directed to their most relevant dashboard upon login.

Key benefits of this implementation:
- **Improved User Experience**: Users see relevant information immediately
- **Role-based Access**: Automatic routing based on user permissions  
- **Extensible Architecture**: Easy to add new dashboard types and widgets
- **Real-time Updates**: Live data refresh and caching
- **Mobile Responsive**: Works on all device types

For additional customizations or advanced features, refer to the Odoo documentation and extend the provided framework according to your specific business requirements.