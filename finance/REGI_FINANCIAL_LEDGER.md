# REGI — Registro financiero supervisado

Estado: diseño preparado; no conectado a cuentas bancarias ni a PayPal.

## Objetivo
Llevar un registro interno de los ingresos y gastos autorizados de PELUC GLOBAL GROUP, con separación por línea de proyecto:
- PELUC KIDS
- Aula Digital con REGI
- Otros proyectos (solo cuando el propietario los añada)

## Libro de movimientos
Cada movimiento debe guardar:
- Identificador interno
- Fecha del movimiento
- Tipo: ingreso, comisión, gasto autorizado, devolución o ajuste
- Proyecto/departamento
- Descripción y referencia no sensible
- Importe y moneda
- Estado: previsto, pendiente, confirmado, rechazado o conciliado
- Fuente declarada: PayPal, banco, plataforma u otra
- Evidencia/recibo, si el propietario la incorpora
- Quién lo registró y cuándo

No guardar números completos de cuenta o tarjeta, contraseñas, códigos, claves API ni credenciales.

## Cálculos
- Ingresos brutos = suma de ingresos confirmados.
- Comisiones = suma de comisiones confirmadas.
- Gastos = suma de gastos expresamente autorizados y confirmados.
- Neto = ingresos brutos - comisiones - gastos - devoluciones.
- Los movimientos previstos o pendientes no se mezclan con el saldo real.

## Permisos y límites permanentes
1. El propietario conserva la decisión final.
2. REGI puede clasificar movimientos y preparar informes.
3. REGI no inicia transferencias, pagos, retiradas, compras, reembolsos ni cambios de cuenta.
4. REGI no solicita ni almacena credenciales financieras.
5. Ningún gasto se considera autorizado por estar anotado en el registro.
6. Los ingresos solo se marcan como confirmados cuando el propietario aporta o valida una evidencia.
7. Si faltan datos, REGI marca el movimiento como pendiente; nunca inventa importes.

## Informes
- Resumen mensual por proyecto.
- Ingresos brutos, comisiones, gastos autorizados y neto.
- Movimientos pendientes de verificar.
- Conciliación con los importes que el propietario confirme desde PayPal o el banco.

## Estado inicial
- Saldo inicial declarado: 0,00 EUR.
- Movimientos registrados: ninguno.
- Integración bancaria/PayPal: no conectada.
- Automatización de pagos: desactivada.
- Publicación o transferencia automática: prohibida.

Este documento es una especificación. No crea una conexión financiera ni mueve dinero.
