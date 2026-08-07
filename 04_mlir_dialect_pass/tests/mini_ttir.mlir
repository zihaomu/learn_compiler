module {
  tt.func public @mini(%x: !tt.ptr<f32>, %out: !tt.ptr<f32>) {
    %v = tt.load %x : tensor<4xf32>
    %zero = arith.constant dense<0.0> : tensor<4xf32>
    %sum = tt.addf %v, %zero : tensor<4xf32>
    tt.store %out, %sum : tensor<4xf32>
    tt.return
  }
}
