
from odoo import models, fields, api
# ----------------------------
# Categoría para Dashboard
# ----------------------------
class ChefCategory(models.Model):
    _name = "chef.category"
    _description = "Categoría del Dashboard"

    name = fields.Char(string="Nombre", required=True)

# ----------------------------
# Dashboard
# ----------------------------
class ChefDashboard(models.Model):
    _name = "chef.dashboard"
    _description = "Dashboard Chef"

    name = fields.Char(default="Dashboard")
    category_id = fields.Many2one('chef.category', string="Categoría")

    inventario_count = fields.Integer(compute="_compute_counts")
    personal_count = fields.Integer(compute="_compute_counts")
    recetas_count = fields.Integer(compute="_compute_counts")
    presupuesto_count = fields.Integer(compute="_compute_counts")

    @api.depends('category_id')
    def _compute_counts(self):
        for record in self:
            domain = []
            if record.category_id:
                domain = [('category_id', '=', record.category_id.id)]
            record.inventario_count = self.env['chef.inventario'].search_count(domain)
            record.personal_count = self.env['chef.personal'].search_count(domain)
            record.recetas_count = self.env['chef.recetas'].search_count(domain)
            record.presupuesto_count = self.env['chef.presupuesto'].search_count(domain)

    @api.model
    def create(self, vals):
        vals.setdefault('name', 'Dashboard')
        return super().create(vals)

# ----------------------------
# Inventario
# ----------------------------
class ChefInventario(models.Model):
    _name = "chef.inventario"
    _description = "Inventario del Chef"

    name = fields.Char(string="Nombre", required=True)
    quantity = fields.Float(string="Cantidad", required=True)
    unity = fields.Selection([
        ('kg', 'Kilogramos'),
        ('g', 'Gramos'),
        ('l', 'Litros'),
        ('ud', 'Unidades'),
    ], string="Unidad")

    price_unit = fields.Float(string="Precio Unitario", required=True, help="Precio por unidad, kg, gramos o litro")
    total_cost = fields.Float(string="Costo Total", compute="_compute_total_cost", store=True)
    currency_id = fields.Many2one('res.currency', string='Moneda', default=lambda self: self.env.company.currency_id)

    fecha_entrada = fields.Date(string="Fecha de Entrada")
    fecha_salida = fields.Date(string="Fecha de Salida")
    caducidad = fields.Date(string="Caducidad")
    tipo_producto = fields.Selection([
        ('vegetal', 'Vegetal'),
        ('fruta', 'Fruta'),
        ('carne', 'Carne'),
        ('pescado', 'Pescado'),
        ('lacteo', 'Lácteo'),
        ('legumbre', 'Legumbre'),
        ('bebidas', 'Bebidas'),
        ('pollo', 'Pollo'),
        ('pasta', 'Pasta'),
        ('arroz', 'Arroz'),
        ('especias', 'Especias'),
        ('otro', 'Otro')
    ], string="Tipo de Producto")
    ubic = fields.Selection([
        ('almacen', 'Almacén'),
        ('refrigeracion', 'Refrigeración'),
        ('congelacion', 'Congelación'),
    ], string="Ubicación")

    @api.depends('quantity', 'unity', 'price_unit')
    def _compute_total_cost(self):
        for record in self:
            qty = record.quantity
            if record.unity == 'g':       # Convertimos gramos a kilogramos
                qty /= 1000
            # kg, l, ud → se usa directamente
            record.total_cost = qty * record.price_unit

    def action_delete_product(self):
        """Elimina este registro de invenatrio"""
        for record in self:
            record.unlink()
        return True




# ----------------------------
# Wizard para añadir productos
# ----------------------------
class ChefInventarioWizard(models.TransientModel):
    _name = "chef.inventario.wizard"
    _description = "Wizard para añadir un nuevo producto"

    name = fields.Char(string="Nombre", required=True)
    quantity = fields.Float(string="Cantidad", required=True)
    unity = fields.Selection([
        ('kg', 'Kilogramos'),
        ('g', 'Gramos'),
        ('l', 'Litros'),
        ('ud', 'Unidades'),
    ], string="Unidad")
    price_unit = fields.Float(string="Precio Unitario", required=True)

    fecha_entrada = fields.Date(string="Fecha de Entrada")
    fecha_salida = fields.Date(string="Fecha de Salida")
    caducidad = fields.Date(string="Caducidad")
    tipo_producto = fields.Selection([
        ('vegetal', 'Vegetal'),
        ('fruta', 'Fruta'),
        ('carne', 'Carne'),
        ('pescado', 'Pescado'),
        ('lacteo', 'Lácteo'),
        ('legumbre', 'Legumbre'),
        ('bebidas', 'Bebidas'),
        ('pollo', 'Pollo'),
        ('pasta', 'Pasta'),
        ('arroz', 'Arroz'),
        ('especias', 'Especias'),
        ('otro', 'Otro')
    ], string="Tipo de Producto")
    ubic = fields.Selection([
        ('almacen', 'Almacén'),
        ('refrigeracion', 'Refrigeración'),
        ('congelacion', 'Congelación'),
    ], string="Ubicación")

    def action_add_product(self):
        """Crea el producto en el inventario principal"""
        self.env['chef.inventario'].create({
            'name': self.name,
            'quantity': self.quantity,
            'unity': self.unity,
            'price_unit': self.price_unit,
            'fecha_entrada': self.fecha_entrada,
            'fecha_salida': self.fecha_salida,
            'caducidad': self.caducidad,
            'tipo_producto': self.tipo_producto,
            'ubic': self.ubic,
        })
        return {'type': 'ir.actions.act_window_close'}

# ----------------------------
# Personal
# ----------------------------
class ChefPersonal(models.Model):
    _name = "chef.personal"
    _description = "Personal del Chef"

    name = fields.Char(string="Nombre", required=True)
    puesto_trabajo = fields.Selection([
        ('cocinero', 'Cocinero'),
        ('camarero', 'Camarero'),
        ('fregadero', 'Fregadero'),
    ], string='Puesto de Trabajo', required=True)
    
    horas = fields.Selection([
        ('20-30', '20-30 horas'),
        ('40', '40 horas'),
    ], string='Horas semanales', required=True)
    
    area = fields.Selection([
        ('cocina', 'Cocina'),
        ('sala', 'Sala'),
        ('fregadero', 'Fregadero'),
    ], string='Área', readonly=True)

    horario = fields.Char(string="Horario empleado")

    @api.onchange('puesto_trabajo')
    def _onchange_area(self):
        mapping = {
            'cocinero': 'cocina',
            'camarero': 'sala',
            'fregadero': 'fregadero',
        }
        if self.puesto_trabajo in mapping:
            self.area = mapping[self.puesto_trabajo]

    @api.model
    def create(self, vals):
        mapping = {
            'cocinero': 'cocina',
            'camarero': 'sala',
            'fregadero': 'fregadero',
        }
        if 'puesto_trabajo' in vals:
            vals['area'] = mapping.get(vals['puesto_trabajo'])
        return super().create(vals)

    def write(self, vals):
        mapping = {
            'cocinero': 'cocina',
            'camarero': 'sala',
            'fregadero': 'fregadero',
        }
        if 'puesto_trabajo' in vals:
            vals['area'] = mapping.get(vals['puesto_trabajo'])
        return super().write(vals)
    
    def action_delete_employee(self):
        """Elimina este registro"""
        for record in self:
            record.unlink()
        return True



class ChefPersonalWizard(models.TransientModel):
    _name = 'chef.personal.wizard'
    _description = 'Wizard para añadir empleado'

    name = fields.Char(string='Nombre', required=True)
    puesto_trabajo = fields.Selection([
        ('cocinero', 'Cocinero'),
        ('camarero', 'Camarero'),
        ('fregadero', 'Fregadero'),
    ], string='Puesto de Trabajo', required=True)
    
    horas = fields.Selection([
        ('20-30', '20-30 horas'),
        ('40', '40 horas'),
    ], string='Horas semanales', required=True)
    
    area = fields.Selection([
        ('cocina', 'Cocina'),
        ('sala', 'Sala'),
        ('fregadero', 'Fregadero'),
    ], string='Área', readonly=True)

    @api.onchange('puesto_trabajo')
    def _onchange_area(self):
        mapping = {
            'cocinero': 'cocina',
            'camarero': 'sala',
            'fregadero': 'fregadero',
        }
        if self.puesto_trabajo in mapping:
            self.area = mapping[self.puesto_trabajo]

    def action_add_employee(self):
        mapping = {
            'cocinero': 'cocina',
            'camarero': 'sala',
            'fregadero': 'fregadero',
        }
        self.env['chef.personal'].create({
            'name': self.name,
            'puesto_trabajo': self.puesto_trabajo,
            'horas': self.horas,
            'area': mapping.get(self.puesto_trabajo),
        })
        return {'type': 'ir.actions.act_window_close'}


# ----------------------------
# Recetas
# ----------------------------
class ChefRecetas(models.Model):
    _name = 'chef.recetas'
    _description = 'Recetas del Chef'

    name = fields.Char(string='Nombre', required=True)

# ----------------------------
# Presupuesto
# ----------------------------
class ChefPresupuesto(models.Model):
    _name = 'chef.presupuesto'
    _description = 'Presupuesto del Chef'

    name = fields.Char(string='Nombre', required=True)
