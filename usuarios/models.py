from django.db import models

class Usuario(models.Model):
    nombre = models.CharField(max_length=50)
    apellido = models.CharField(max_length=50)
    email = models.EmailField(unique=True)
    contrasenia = models.CharField(max_length=128)  # Se recomienda usar un hash para almacenar contraseñas

    def __str__(self):
        return f"{self.nombre} {self.apellido}"