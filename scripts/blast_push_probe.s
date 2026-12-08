.intel_syntax noprefix
.code32
.org 0
cave:
  add word ptr [esi+0x4b], ax
  push eax
  push ebx
  push ecx
  mov ecx, dword ptr ds:0xd0b9c0
  cmp ecx, 99
  jae skip
  mov ebx, ecx
  shl ebx, 4
  add ebx, 0xd0b9d0
  mov ecx, dword ptr ds:0x89d188
  mov dword ptr [ebx], ecx
  mov cx, word ptr [esi+0x24]
  mov word ptr [ebx+4], cx
  mov cx, word ptr [edi+0x24]
  mov word ptr [ebx+6], cx
  mov cl, byte ptr [edi+0x68]
  mov byte ptr [ebx+8], cl
  mov word ptr [ebx+0xa], ax
  mov word ptr [ebx+0xc], bp
  mov cx, word ptr [esi+0x4b]
  mov word ptr [ebx+0xe], cx
  inc dword ptr ds:0xd0b9c0
skip:
  pop ecx
  pop ebx
  pop eax
  cmp byte ptr [esi+0x2a], 1
  ret
