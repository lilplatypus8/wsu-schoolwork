`timescale 1ns / 1ps
//////////////////////////////////////////////////////////////////////////////////
// Company: 
// Engineer: 
// 
// Create Date: 11/26/2026 01:08:07 PM
// Design Name: 
// Module Name: tb_half_adder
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


// tb_half_adder.v
// Testbench for half_adder. Applies all 4 input combinations.
`timescale 1ns/1ps
module tb_half_adder;
    reg a, b;
    wire sum, carry;
    integer i;
    integer errors = 0;
    half_adder uut (.a(a), .b(b), .sum(sum), .carry(carry));
    initial begin
        $display(" a b | carry sum");
        for (i = 0; i < 4; i = i + 1) begin
            {a, b} = i;
            #10;
            $display(" %b %b | %b %b", a, b, carry, sum);
            if ({carry, sum} !== a + b) errors = errors + 1;
        end
        if (errors == 0) $display("PASS: all 4 cases correct");
        else $display("FAIL: %0d errors", errors);
        $finish;
    end
endmodule
