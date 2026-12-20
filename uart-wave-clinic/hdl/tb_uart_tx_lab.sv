`timescale 1ns/1ps
module tb_uart_tx_lab;
    localparam integer CLOCKS_PER_BIT = 5208;
    reg clk=0, reset=1, start=0, force_bad_stop=0;
    reg [7:0] data=0;
    wire tx, busy;
    integer csv;
    reg prev_tx=1;
    always #10 clk=~clk;
    uart_tx_lab #(.CLOCKS_PER_BIT(CLOCKS_PER_BIT)) dut
      (.clk(clk),.reset(reset),.start(start),.data(data),.force_bad_stop(force_bad_stop),.tx(tx),.busy(busy));

    // Capture stable levels after the active clock edge; timestamps are seconds.
    always @(negedge clk) if (tx !== prev_tx && (tx === 1'b0 || tx === 1'b1)) begin
        $fdisplay(csv,"%0.12f,%0d",$realtime*1.0e-9,tx);
        prev_tx=tx;
    end
    task send;
        input [7:0] value;
        input bad_stop;
        begin
            @(negedge clk); data=value; force_bad_stop=bad_stop; start=1;
            @(negedge clk); start=0;
            wait(busy==0);
            repeat(CLOCKS_PER_BIT) @(negedge clk);
        end
    endtask
    initial begin
        csv=$fopen("uart_50mhz_9600.csv","w");
        if (!csv) $fatal(1,"Could not open output CSV");
        $fdisplay(csv,"time_s,level");
        $fdisplay(csv,"0,1");
        repeat(5) @(negedge clk);
        reset=0;
        send(8'h55,0);
        send(8'h41,0);
        send(8'h00,1);
        #1;
        $fdisplay(csv,"%0.12f,%0d",$realtime*1.0e-9,tx);
        $fclose(csv);
        $display("CAPTURE COMPLETE: 55 OK, 41 OK, 00 deliberately bad stop");
        $finish;
    end
endmodule
