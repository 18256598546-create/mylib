module uart_tx_lab #(
    parameter integer CLOCKS_PER_BIT = 5208
)(
    input wire clk, reset, start,
    input wire [7:0] data,
    input wire force_bad_stop,
    output reg tx, busy
);
    integer ticks;
    reg [3:0] symbol;
    reg [9:0] frame;
    always @(posedge clk) begin
        if (reset) begin
            tx <= 1'b1; busy <= 1'b0; ticks <= 0; symbol <= 0; frame <= 10'h3FF;
        end else if (!busy) begin
            if (start) begin
                frame <= {~force_bad_stop, data, 1'b0};
                tx <= 1'b0; busy <= 1'b1; ticks <= 0; symbol <= 0;
            end
        end else if (ticks == CLOCKS_PER_BIT-1) begin
            ticks <= 0;
            if (symbol == 9) begin
                tx <= 1'b1; busy <= 1'b0;
            end else begin
                symbol <= symbol + 1'b1;
                tx <= frame[1];
                frame <= {1'b1, frame[9:1]};
            end
        end else ticks <= ticks + 1;
    end
endmodule
