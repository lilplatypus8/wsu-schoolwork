`timescale 1ns / 1ps
//////////////////////////////////////////////////////////////////////////////////
// Company: 
// Engineer: 
// 
// Create Date: 11/26/2026 01:46:01 PM
// Design Name: 
// Module Name: tb_full_adder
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

// tb_full_adder.v
// Testbench for full_adder. Applies all 8 input combinations.
`timescale 1ns/1ps
    module tb_full_adder;
    reg a, b, cin;
    wire sum, cout;
    integer i;
    integer errors = 0;
    
    full_adder uut (.a(a), .b(b), .cin(cin), .sum(sum), .cout(cout));
    
    initial begin
        $display(" a b cin | cout sum");
        for (i = 0; i < 8; i = i + 1) begin
            {a, b, cin} = i;
            #10;
            $display(" %b %b %b | %b %b", a, b, cin, cout, sum);
            if ({cout, sum} !== a + b + cin) errors = errors + 1;
        end
        if (errors == 0) $display("PASS: all 8 cases correct");
        else $display("FAIL: %0d errors", errors);
        $finish;
    end
endmodule