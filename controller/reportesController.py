# controllers/reportes_controller.py
from flask import Blueprint, jsonify, request
from orm.modelos import Evento, Invitacion, Invitado
from peewee import DoesNotExist
from datetime import datetime
import json

reportes_bp = Blueprint('reportes', __name__)

# --------------------------------------------------------------------------
# FUNCIONES AUXILIARES PARA REPORTES
# --------------------------------------------------------------------------

def calcular_estadisticas_evento(evento_id):
    """Calcula todas las estadísticas para un evento"""
    try:
        # Obtener todas las invitaciones del evento
        invitaciones = (Invitacion
                       .select(Invitacion, Invitado)
                       .join(Invitado)
                       .where(Invitacion.evento == evento_id))
        
        total_invitados = len(invitaciones)
        confirmados = sum(1 for inv in invitaciones if inv.confirmo)
        asistieron = sum(1 for inv in invitaciones if inv.asistio)
        no_asistieron = sum(1 for inv in invitaciones if not inv.asistio and inv.confirmo)
        no_confirmados = sum(1 for inv in invitaciones if not inv.confirmo)
        pendientes = no_confirmados
        
        # Calcular porcentajes
        porcentaje_confirmados = round((confirmados / total_invitados * 100) if total_invitados > 0 else 0, 1)
        porcentaje_asistencia = round((asistieron / total_invitados * 100) if total_invitados > 0 else 0, 1)
        porcentaje_no_asistencia = round((no_asistieron / total_invitados * 100) if total_invitados > 0 else 0, 1)
        porcentaje_pendientes = round((pendientes / total_invitados * 100) if total_invitados > 0 else 0, 1)
        
        # Estadísticas por carácter
        por_caracter = {}
        for inv in invitaciones:
            caracter = inv.invitado.caracter or 'Invitado'
            if caracter not in por_caracter:
                por_caracter[caracter] = {
                    'total': 0,
                    'confirmados': 0,
                    'asistieron': 0
                }
            
            por_caracter[caracter]['total'] += 1
            if inv.confirmo:
                por_caracter[caracter]['confirmados'] += 1
            if inv.asistio:
                por_caracter[caracter]['asistieron'] += 1
        
        # Calcular porcentajes por carácter
        for caracter, stats in por_caracter.items():
            stats['porcentaje_asistencia'] = round((stats['asistieron'] / stats['total'] * 100) if stats['total'] > 0 else 0, 1)
        
        return {
            'total_invitados': total_invitados,
            'confirmados': confirmados,
            'asistieron': asistieron,
            'no_asistieron': no_asistieron,
            'no_confirmados': no_confirmados,
            'pendientes': pendientes,
            'porcentaje_confirmados': porcentaje_confirmados,
            'porcentaje_asistencia': porcentaje_asistencia,
            'porcentaje_no_asistencia': porcentaje_no_asistencia,
            'porcentaje_pendientes': porcentaje_pendientes,
            'por_caracter': por_caracter
        }
    
    except Exception as e:
        print(f"❌ Error calculando estadísticas: {e}")
        return {}

def evento_finalizado(evento):
    """Determina si un evento ya finalizó"""
    if not evento.fecha:
        return False
    
    fecha_evento = evento.fecha
    hoy = datetime.now().date()
    
    return fecha_evento < hoy

# --------------------------------------------------------------------------
# ENDPOINTS DE REPORTES
# --------------------------------------------------------------------------

# GET /api/reportes/evento/<int:evento_id>
@reportes_bp.route('/evento/<int:evento_id>', methods=['GET'])
def generar_reporte_evento(evento_id):
    """Genera reporte completo para un evento específico"""
    try:
        # Obtener el evento
        evento = Evento.get(Evento.id == evento_id)
        
        # Obtener todas las invitaciones con datos completos
        invitaciones = (Invitacion
                       .select(Invitacion, Invitado)
                       .join(Invitado)
                       .where(Invitacion.evento == evento_id))
        
        # Serializar invitaciones para el reporte
        invitaciones_data = []
        for inv in invitaciones:
            invitaciones_data.append({
                'id': inv.id,
                'invitado': {
                    'id': inv.invitado.id,
                    'nombre': inv.invitado.nombre,
                    'apellido': inv.invitado.apellido,
                    'dni': inv.invitado.dni,
                    'correo': inv.invitado.correo,
                    'telefono': inv.invitado.telefono,
                    'caracter': inv.invitado.caracter
                },
                'confirmo': inv.confirmo,
                'asistio': inv.asistio,
                'ubicacion': inv.ubicacion,
                'hora_asistencia': inv.hora_asistencia.isoformat() if inv.hora_asistencia else None
            })
        
        # Calcular estadísticas
        estadisticas = calcular_estadisticas_evento(evento_id)
        
        # Determinar tipo de reporte disponible
        es_evento_finalizado = evento_finalizado(evento)
        
        return jsonify({
            'evento': {
                'id': evento.id,
                'nombre': evento.nombre,
                'fecha': evento.fecha.isoformat() if evento.fecha else None,
                'hora': evento.hora,
                'finalizado': es_evento_finalizado
            },
            'invitaciones': invitaciones_data,
            'estadisticas': estadisticas,
            'disponible_evaluacion_final': es_evento_finalizado
        })
        
    except Evento.DoesNotExist:
        return jsonify({'error': 'Evento no encontrado'}), 404
    except Exception as e:
        print(f"❌ Error generando reporte: {e}")
        return jsonify({'error': f'Error al generar reporte: {str(e)}'}), 500

# GET /api/reportes/evento/<int:evento_id>/estadisticas
@reportes_bp.route('/evento/<int:evento_id>/estadisticas', methods=['GET'])
def obtener_estadisticas_evento(evento_id):
    """Obtiene solo las estadísticas de un evento"""
    try:
        evento = Evento.get(Evento.id == evento_id)
        estadisticas = calcular_estadisticas_evento(evento_id)
        
        return jsonify({
            'evento': {
                'id': evento.id,
                'nombre': evento.nombre,
                'fecha': evento.fecha.isoformat() if evento.fecha else None
            },
            'estadisticas': estadisticas
        })
        
    except Evento.DoesNotExist:
        return jsonify({'error': 'Evento no encontrado'}), 404
    except Exception as e:
        return jsonify({'error': f'Error al obtener estadísticas: {str(e)}'}), 500

# GET /api/reportes/evento/<int:evento_id>/lista-invitados
@reportes_bp.route('/evento/<int:evento_id>/lista-invitados', methods=['GET'])
def obtener_lista_invitados(evento_id):
    """Obtiene la lista completa de invitados para reporte"""
    try:
        evento = Evento.get(Evento.id == evento_id)
        
        invitaciones = (Invitacion
                       .select(Invitacion, Invitado)
                       .join(Invitado)
                       .where(Invitacion.evento == evento_id))
        
        invitaciones_data = []
        for inv in invitaciones:
            invitaciones_data.append({
                'id': inv.id,
                'invitado': {
                    'id': inv.invitado.id,
                    'nombre': inv.invitado.nombre,
                    'apellido': inv.invitado.apellido,
                    'dni': inv.invitado.dni,
                    'correo': inv.invitado.correo,
                    'telefono': inv.invitado.telefono,
                    'caracter': inv.invitado.caracter
                },
                'confirmo': inv.confirmo,
                'asistio': inv.asistio,
                'ubicacion': inv.ubicacion,
                'hora_asistencia': inv.hora_asistencia.isoformat() if inv.hora_asistencia else None
            })
        
        return jsonify({
            'evento': {
                'id': evento.id,
                'nombre': evento.nombre,
                'fecha': evento.fecha.isoformat() if evento.fecha else None
            },
            'invitaciones': invitaciones_data,
            'total': len(invitaciones_data)
        })
        
    except Evento.DoesNotExist:
        return jsonify({'error': 'Evento no encontrado'}), 404
    except Exception as e:
        return jsonify({'error': f'Error al obtener lista de invitados: {str(e)}'}), 500

# POST /api/reportes/evento/<int:evento_id>/exportar-pdf
@reportes_bp.route('/evento/<int:evento_id>/exportar-pdf', methods=['POST'])
def exportar_reporte_pdf(evento_id):
    """Endpoint para exportar reporte a PDF (simulado por ahora)"""
    try:
        data = request.get_json() or {}
        observaciones = data.get('observaciones', '')
        
        # Por ahora simulamos la exportación
        # En una implementación real, aquí generarías el PDF
        print(f"📄 Generando PDF para evento {evento_id}")
        print(f"📝 Observaciones: {observaciones}")
        
        return jsonify({
            'mensaje': 'PDF generado exitosamente (simulación)',
            'evento_id': evento_id,
            'archivo': f"reporte_evento_{evento_id}.pdf",
            'observaciones_incluidas': bool(observaciones)
        })
        
    except Exception as e:
        return jsonify({'error': f'Error al exportar PDF: {str(e)}'}), 500

# POST /api/reportes/evento/<int:evento_id>/exportar-excel
@reportes_bp.route('/evento/<int:evento_id>/exportar-excel', methods=['POST'])
def exportar_reporte_excel(evento_id):
    """Endpoint para exportar reporte a Excel (simulado por ahora)"""
    try:
        data = request.get_json() or {}
        observaciones = data.get('observaciones', '')
        
        # Por ahora simulamos la exportación
        print(f"📊 Generando Excel para evento {evento_id}")
        print(f"📝 Observaciones: {observaciones}")
        
        return jsonify({
            'mensaje': 'Excel generado exitosamente (simulación)',
            'evento_id': evento_id,
            'archivo': f"reporte_evento_{evento_id}.xlsx",
            'observaciones_incluidas': bool(observaciones)
        })
        
    except Exception as e:
        return jsonify({'error': f'Error al exportar Excel: {str(e)}'}), 500

# GET /api/reportes/test
@reportes_bp.route('/test', methods=['GET'])
def test_reportes():
    """Endpoint de prueba para reportes"""
    try:
        total_eventos = Evento.select().count()
        return jsonify({
            'mensaje': 'Módulo de reportes funcionando',
            'total_eventos': total_eventos,
            'status': 'OK'
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500