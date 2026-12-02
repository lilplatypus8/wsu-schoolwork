`timescale 1ns / 1ps
//////////////////////////////////////////////////////////////////////////////////
// Company: 
// Engineer: 
// 
// Create Date: 11/26/2026 04:22:12 PM
// Design Name: 
// Module Name: tb_adder4
// Project Name: 
// Target Devices: 
// Tool Versions: 
// Description: 
// 
// Dependencies: 
// 
// Revision:
// Revision 0.01 - File Created
// Additional Comments:
// 
//////////////////////////////////////////////////////////////////////////////////

// tb_adder4.v
// Testbench for ripple_adder4. Applies all 512 input combinations
// (16 values of a x 16 values of b x 2 values of cin).
`timescale 1ns/1ps
module tb_adder4;
    reg [3:0] a, b;
    reg cin;
    wire [3:0] sum;
    wire cout;
    integer i;
    integer errors = 0;
    ripple_adder4 uut (.a(a), .b(b), .cin(cin), .sum(sum), .cout(cout));
    initial begin
        for (i = 0; i < 512; i = i + 1) begin
            {a, b, cin} = i;
            #10;
            if ({cout, sum} !== a + b + cin) begin
                errors = errors + 1;
                $display("ERROR: a=%0d b=%0d cin=%0d -> got %0d, expected %0d",
                    a, b, cin, {cout, sum}, a + b + cin);
            end
        end
        if (errors == 0) $display("PASS: all 512 cases correct");
        else $display("FAIL: %0d errors", errors);
        $finish;
    end
endmodule
