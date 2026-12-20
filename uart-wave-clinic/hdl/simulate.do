onerror {quit -code 1}
if {![file exists work]} {vlib work}
vlog -sv uart_tx_lab.v tb_uart_tx_lab.sv
vsim -onfinish stop work.tb_uart_tx_lab
run -all
quit -f
