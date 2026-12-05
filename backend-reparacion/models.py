from sqlalchemy import Column, Integer, String, Float, ForeignKey, DateTime, Text, Enum, Boolean,func
from sqlalchemy.orm import relationship
from database import Base,engine
from sqlalchemy.sql import func
import enum
import models
from datetime import datetime
class RolEnum(str, enum.Enum):
    admin = "admin"
    cliente = "cliente"
    tecnico = "tecnico"
    recepcionista = "recepcionista"


class EstadoServicioEnum(str, enum.Enum):
    Pendiente = "Pendiente"
    Recibido = "Recibido"
    Diagnostico = "Diagnóstico"
    Esperando_aprobacion = "Esperando aprobación"  # <--- Debe tener la tilde y el espacio exacto
    En_reparacion = "En reparación"               # <--- Con espacio y tilde
    Listo_para_entrega = "Listo para entrega"     # <--- Con espacio
    Entregado = "Entregado"
    Cancelado = "Cancelado"
    
class Usuario(Base):
    __tablename__ = "usuarios"
    id = Column(Integer, primary_key=True, index=True)
    
    email = Column(String, unique=True, index=True, nullable=False)
    password_hash = Column(String, nullable=False)
    rol = Column(Enum(RolEnum), default=RolEnum.cliente)
    fecha_registro = Column(DateTime, default=datetime.utcnow)
    primer_ingreso = Column(Boolean, default=True)
    activo = Column(Boolean, default=True)

class Cliente(Base):
    __tablename__ = "clientes"
    id = Column(Integer, primary_key=True, index=True)
    usuario_id = Column(Integer, ForeignKey("usuarios.id"), unique=True)
    nombre_completo = Column(String, nullable=False)
    documento_identidad = Column(String)
    telefono = Column(String)
    direccion = Column(String)
    
    usuario = relationship("Usuario")
    equipos = relationship("Equipo", back_populates="cliente")

class Tecnico(Base):
    __tablename__ = "tecnicos"
    id = Column(Integer, primary_key=True, index=True)
    usuario_id = Column(Integer, ForeignKey("usuarios.id"), unique=True)
    nombre_completo = Column(String, nullable=False)
    especialidad = Column(String)
    
    usuario = relationship("Usuario")

class Equipo(Base):
    __tablename__ = "equipos"
    id = Column(Integer, primary_key=True, index=True)
    cliente_id = Column(Integer, ForeignKey("clientes.id"))
    marca = Column(String, nullable=False)
    modelo = Column(String, nullable=False)
    numero_serie = Column(String)
    accesorios = Column(Text)
    
    cliente = relationship("Cliente", back_populates="equipos")
    servicios = relationship("Servicio", back_populates="equipo")


class Servicio(Base):
    __tablename__ = "servicios"
    id = Column(Integer, primary_key=True, index=True)
    codigo_servicio = Column(String, unique=True, index=True, nullable=False)
    equipo_id = Column(Integer, ForeignKey("equipos.id"))
    tecnico_id = Column(Integer, ForeignKey("tecnicos.id"), nullable=True)
    descripcion_falla = Column(Text, nullable=False)
    estado = Column(String, default="Pendiente", nullable=False)
     
    # 👈 ¡Añade estas dos líneas que faltaban en tu modelo!
    costo_estimado = Column(Float, nullable=True)
    costo_final = Column(Float, nullable=True)
    
    es_express = Column(Boolean, default=False, nullable=False)
    catalogo_servicio_id = Column(Integer, ForeignKey("catalogo_servicios.id"), nullable=True)
    
    fecha_ingreso = Column(DateTime, default=datetime.utcnow)
    fecha_salida = Column(DateTime, nullable=True)
    garantia_dias = Column(Integer, default=30, nullable=True)
    fecha_vencimiento_garantia = Column(DateTime, nullable=True)
    equipo = relationship("Equipo", back_populates="servicios")
    tecnico = relationship("Tecnico")
    diagnostico = relationship("Diagnostico", back_populates="servicio", uselist=False)
    historial = relationship("HistorialEstado", back_populates="servicio")
    repuestos = relationship("ServicioRepuesto", back_populates="servicio")
    catalogo_servicio = relationship("CatalogoServicio", back_populates="servicios")

class Diagnostico(Base):
    __tablename__ = "diagnosticos"
    id = Column(Integer, primary_key=True, index=True)
    servicio_id = Column(Integer, ForeignKey("servicios.id"), unique=True)
    falla_encontrada = Column(Text)

    observaciones = Column(Text)
    fecha_diagnostico = Column(DateTime, default=datetime.utcnow)
    
    servicio = relationship("Servicio", back_populates="diagnostico")

class Repuesto(Base):
    __tablename__ = "repuestos"
    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String, nullable=False)
    descripcion = Column(Text)
    costo = Column(Float)
    stock = Column(Integer, default=0)

class ServicioRepuesto(Base):
    __tablename__ = "servicio_repuestos"
    __table_args__ = {'extend_existing': True} # 👈 Evita errores de redefinición
    
    id = Column(Integer, primary_key=True, index=True)
    servicio_id = Column(Integer, ForeignKey("servicios.id"))
    repuesto_id = Column(Integer, ForeignKey("repuestos.id"))
    cantidad = Column(Integer, default=1)
    precio_unitario = Column(Float, nullable=True) # Incluimos el campo de precio de tu segunda versión
    
    # Relaciones obligatorias para el back_populates
    servicio = relationship("Servicio", back_populates="repuestos")
    repuesto = relationship("Repuesto")

class HistorialEstado(Base):
    __tablename__ = "historial_estados"
    id = Column(Integer, primary_key=True, index=True)
    servicio_id = Column(Integer, ForeignKey("servicios.id"))
    estado_anterior = Column(String)
    estado_nuevo = Column(String, nullable=False)
    fecha_cambio = Column(DateTime, default=datetime.utcnow)
    observaciones = Column(Text)
    
    servicio = relationship("Servicio", back_populates="historial")

class ServicioActividad(Base):
    __tablename__ = "servicios_actividades"

    id = Column(Integer, primary_key=True, index=True)
    servicio_id = Column(Integer, ForeignKey("servicios.id", ondelete="CASCADE"))
    descripcion = Column(Text, nullable=False)
    costo = Column(Float, nullable=False, default=0.0)

class ServicioFoto(Base):
    __tablename__ = "servicios_fotos"

    id = Column(Integer, primary_key=True, index=True)
    servicio_id = Column(Integer, ForeignKey("servicios.id", ondelete="CASCADE"))
    url_foto = Column(Text, nullable=False)
    fecha_subida = Column(DateTime, server_default=func.now())
    
# Verifica que tu modelo en models.py tenga estos campos exactos:
class Incidente(Base):
    __tablename__ = "incidentes"

    id = Column(Integer, primary_key=True, index=True)
    servicio_id = Column(Integer, ForeignKey("servicios.id"), nullable=False)
    usuario_id = Column(Integer, nullable=False)
    descripcion = Column(Text, nullable=False)
    canal_reporte = Column(String, nullable=True)
    categoria = Column(String, nullable=True)
    prioridad = Column(String, nullable=True)
    sla_limite = Column(DateTime, nullable=True)
    estado = Column(String, default="Registrado")
    solucion_remota = Column(Boolean, default=False)
    es_garantia = Column(Boolean, default=True)
    costo_cero = Column(Boolean, default=True)
    diagnostico_resolucion = Column(Text, nullable=True)
    fecha_creacion = Column(DateTime(timezone=True), server_default=func.now())
    fecha_cierre = Column(DateTime(timezone=True), nullable=True)
    calificacion_csat = Column(Integer, nullable=True)
    servicio = relationship("Servicio") 
    
    
class CatalogoServicio(Base):
    __tablename__ = "catalogo_servicios"

    id = Column(Integer, primary_key=True, index=True)
    codigo = Column(String(20), unique=True, index=True, nullable=False)
    nombre = Column(String(120), nullable=False)
    categoria = Column(String(50), nullable=False)
    descripcion = Column(Text, nullable=True)
    precio = Column(Float, default=0.0, nullable=False)
    es_express = Column(Boolean, default=False, nullable=False)
    tiempo_estimado = Column(String(40), nullable=True)
    activo = Column(Boolean, default=True, nullable=False)

    servicios = relationship("Servicio", back_populates="catalogo_servicio")