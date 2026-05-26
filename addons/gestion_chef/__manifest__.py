{
    "name": "Gestión Chef",
    "version": "16.0.1.0.0",
    "summary": "Gestión de personal, inventarios, presupuestos y recetas",
    "category": "Operations",
    "author": "BSC",
    "depends": ["base", "web"],
    "data": [
        'security/ir.model.access.csv', 
        'data/dashboard_data.xml',
        'views/chef_views.xml',
        'views/inventario_views.xml',
        'views/personal_views.xml',
        'views/recetas_views.xml',
        'views/presupuestos_views.xml',
        ],
    
    "application": True,
    "installable": True,
}
