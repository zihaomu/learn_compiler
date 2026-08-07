llvm.func @add_kernel(%arg0: !llvm.ptr, %arg1: !llvm.ptr, %arg2: !llvm.ptr, %arg3: i32) attributes {llvm.emit_c_interface} {
  %lane = llvm.call @llvm.nvvm.read.ptx.sreg.tid.x() : () -> i32
  %ptr = llvm.getelementptr %arg0[%lane] : (!llvm.ptr, i32) -> !llvm.ptr
  %x = llvm.load %ptr : !llvm.ptr -> f32
  %out_ptr = llvm.getelementptr %arg2[%lane] : (!llvm.ptr, i32) -> !llvm.ptr
  llvm.store %x, %out_ptr : f32, !llvm.ptr
  llvm.return
}
