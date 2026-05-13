from abc import ABC, abstractmethod
from datetime import datetime
import logging

# =========================
# CONFIGURACIÓN DE LOGS
# =========================
logging.basicConfig(
    filename="software_fj_logs.txt",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)
# EXCEPCIONES PERSONALIZADAS
class ClienteError(Exception):
    pass


class ServicioError(Exception):
    pass


class ReservaError(Exception):
    pass



# CLASE ABSTRACTA PERSONA


class Persona(ABC):
    def __init__(self, nombre, documento):
        self.nombre = nombre
        self.documento = documento

    @abstractmethod
    def mostrar_info(self):
        pass


# CLASE CLIENTE
class Cliente(Persona):
    def __init__(self, nombre, documento, correo):
        super().__init__(nombre, documento)

        if not nombre.strip():
            raise ClienteError("El nombre no puede estar vacío")

        if len(documento) < 5:
            raise ClienteError("Documento inválido")

        if "@" not in correo:
            raise ClienteError("Correo inválido")

        self.__correo = correo

    def get_correo(self):
        return self.__correo

    def set_correo(self, nuevo_correo):
        if "@" not in nuevo_correo:
            raise ClienteError("Correo inválido")
        self.__correo = nuevo_correo

    def mostrar_info(self):
        return f"Cliente: {self.nombre} - Documento: {self.documento}"


# CLASE ABSTRACTA SERVICIO
class Servicio(ABC):
    def __init__(self, nombre, tarifa_base):
        self.nombre = nombre

        if tarifa_base <= 0:
            raise ServicioError("La tarifa debe ser mayor que cero")

        self.tarifa_base = tarifa_base

    @abstractmethod
    def calcular_costo(self, horas, descuento=0, impuesto=0):
        pass

    @abstractmethod
    def descripcion(self):
        pass


# SERVICIO RESERVA DE SALAS
class ReservaSala(Servicio):
    def __init__(self, nombre, tarifa_base, capacidad):
        super().__init__(nombre, tarifa_base)
        self.capacidad = capacidad

    def calcular_costo(self, horas, descuento=0, impuesto=0):
        costo = self.tarifa_base * horas
        costo -= costo * descuento
        costo += costo * impuesto
        return costo

    def descripcion(self):
        return f"Servicio de reserva de sala para {self.capacidad} personas"


# SERVICIO ALQUILER EQUIPOS
class AlquilerEquipo(Servicio):
    def __init__(self, nombre, tarifa_base, tipo_equipo):
        super().__init__(nombre, tarifa_base)
        self.tipo_equipo = tipo_equipo

    def calcular_costo(self, horas, descuento=0, impuesto=0):
        costo = (self.tarifa_base * horas) + 5000
        costo -= costo * descuento
        costo += costo * impuesto
        return costo

    def descripcion(self):
        return f"Alquiler de equipo tipo {self.tipo_equipo}"


# SERVICIO ASESORÍA
class AsesoriaEspecializada(Servicio):
    def __init__(self, nombre, tarifa_base, especialidad):
        super().__init__(nombre, tarifa_base)
        self.especialidad = especialidad

    def calcular_costo(self, horas, descuento=0, impuesto=0):
        costo = (self.tarifa_base * horas) + 10000
        costo -= costo * descuento
        costo += costo * impuesto
        return costo

    def descripcion(self):
        return f"Asesoría especializada en {self.especialidad}"


# CLASE RESERVA
class Reserva:
    def __init__(self, cliente, servicio, horas):
        if horas <= 0:
            raise ReservaError("La duración debe ser mayor que cero")

        self.cliente = cliente
        self.servicio = servicio
        self.horas = horas
        self.estado = "Pendiente"

    def confirmar(self):
        try:
            self.estado = "Confirmada"
            logging.info(f"Reserva confirmada para {self.cliente.nombre}")

        except Exception as e:
            logging.error(f"Error al confirmar reserva: {e}")
            raise ReservaError("No se pudo confirmar la reserva") from e

    def cancelar(self):
        try:
            self.estado = "Cancelada"
            logging.info(f"Reserva cancelada para {self.cliente.nombre}")

        except Exception as e:
            logging.error(f"Error al cancelar reserva: {e}")
            raise ReservaError("No se pudo cancelar la reserva") from e

    def procesar_pago(self, descuento=0, impuesto=0.19):
        try:
            costo = self.servicio.calcular_costo(
                self.horas,
                descuento,
                impuesto
            )

        except Exception as e:
            logging.error(f"Error procesando pago: {e}")
            raise ReservaError("Error en el procesamiento del pago") from e

        else:
            logging.info(f"Pago procesado correctamente: ${costo}")
            return costo

        finally:
            logging.info("Finalizó el proceso de pago")

    def mostrar_reserva(self):
        return (
            f"Cliente: {self.cliente.nombre}\n"
            f"Servicio: {self.servicio.nombre}\n"
            f"Horas: {self.horas}\n"
            f"Estado: {self.estado}"
        )
# LISTAS INTERNAS
clientes = []
servicios = []
reservas = []
# FUNCIONES AUXILIARES
def registrar_cliente(nombre, documento, correo):
    try:
        cliente = Cliente(nombre, documento, correo)
        clientes.append(cliente)
        logging.info(f"Cliente registrado: {nombre}")
        print(f"Cliente registrado correctamente: {nombre}")

    except ClienteError as e:
        logging.error(f"Error registrando cliente: {e}")
        print(f"Error: {e}")


def registrar_servicio(servicio):
    try:
        servicios.append(servicio)
        logging.info(f"Servicio registrado: {servicio.nombre}")
        print(f"Servicio registrado: {servicio.nombre}")

    except Exception as e:
        logging.error(f"Error registrando servicio: {e}")
        print(f"Error: {e}")


def crear_reserva(cliente, servicio, horas):
    try:
        reserva = Reserva(cliente, servicio, horas)
        reservas.append(reserva)

        reserva.confirmar()

        total = reserva.procesar_pago(descuento=0.10)

        print("\nRESERVA EXITOSA")
        print(reserva.mostrar_reserva())
        print(f"Total a pagar: ${total}\n")

    except ReservaError as e:
        logging.error(f"Error en reserva: {e}")
        print(f"Error en reserva: {e}")

# MENÚ INTERACTIVO
def mostrar_clientes():
    if not clientes:
        print("No hay clientes registrados")
    else:
        for i, cliente in enumerate(clientes):
            print(f"{i + 1}. {cliente.mostrar_info()}")


def mostrar_servicios():
    if not servicios:
        print("No hay servicios registrados")
    else:
        for i, servicio in enumerate(servicios):
            print(f"{i + 1}. {servicio.nombre} - {servicio.descripcion()}")


while True:
    print("SOFTWARE FJ ")
    print("1. Registrar cliente")
    print("2. Registrar servicio")
    print("3. Crear reserva")
    print("4. Ver clientes")
    print("5. Ver servicios")
    print("6. Salir")

    opcion = input("Seleccione una opción: ")
    # REGISTRAR CLIENTE
    if opcion == "1":
        try:
            nombre = input("Ingrese nombre: ")
            documento = input("Ingrese documento: ")
            correo = input("Ingrese correo: ")

            registrar_cliente(nombre, documento, correo)

        except Exception as e:
            logging.error(f"Error inesperado: {e}")
            print(f"Error: {e}")
    # REGISTRAR SERVICIO
    elif opcion == "2":
        print("Tipos de servicio")
        print("1. Reserva de Sala")
        print("2. Alquiler de Equipos")
        print("3. Asesoría Especializada")

        tipo = input("Seleccione tipo: ")

        try:
            nombre = input("Nombre del servicio: ")
            tarifa = float(input("Tarifa base: "))

            if tipo == "1":
                capacidad = int(input("Capacidad de la sala: "))
                servicio = ReservaSala(nombre, tarifa, capacidad)

            elif tipo == "2":
                equipo = input("Tipo de equipo: ")
                servicio = AlquilerEquipo(nombre, tarifa, equipo)

            elif tipo == "3":
                especialidad = input("Especialidad: ")
                servicio = AsesoriaEspecializada(nombre, tarifa, especialidad)

            else:
                raise ServicioError("Tipo de servicio inválido")

            registrar_servicio(servicio)

        except Exception as e:
            logging.error(f"Error registrando servicio: {e}")
            print(f"Error: {e}")

    # CREAR RESERVA
   
    elif opcion == "3":
        try:
            if not clientes:
                raise ReservaError("No existen clientes registrados")

            if not servicios:
                raise ReservaError("No existen servicios registrados")

            print("CLIENTES DISPONIBLES")
            mostrar_clientes()

            cliente_index = int(input("Seleccione cliente: ")) - 1
            cliente = clientes[cliente_index]

            print("SERVICIOS DISPONIBLES")
            mostrar_servicios()

            servicio_index = int(input("Seleccione servicio: ")) - 1
            servicio = servicios[servicio_index]

            horas = int(input("Cantidad de horas: "))

            crear_reserva(cliente, servicio, horas)

        except Exception as e:
            logging.error(f"Error creando reserva: {e}")
            print(f"Error: {e}")


 # MOSTRAR CLIENTES

    elif opcion == "4":
        mostrar_clientes()

# MOSTRAR SERVICIOS

    elif opcion == "5":
        mostrar_servicios()

   
# SALIR
   
    elif opcion == "6":
        print("Gracias por utilizar Software FJ")
        break

    else:
        print("Opción inválida")
