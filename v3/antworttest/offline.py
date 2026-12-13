"""Disable telemetry and refuse creation of network sockets before local ML runtime imports."""
import os,sys,ctypes,errno
def lock():
 os.environ.update(HF_HUB_OFFLINE='1',HF_HUB_DISABLE_TELEMETRY='1',TRANSFORMERS_OFFLINE='1',DO_NOT_TRACK='1',ORT_DISABLE_TELEMETRY='1')
 if sys.platform!='linux':raise RuntimeError('This reproducibility run requires Linux and libseccomp.')
 lib=ctypes.CDLL('libseccomp.so.2')
 lib.seccomp_init.restype=ctypes.c_void_p
 lib.seccomp_init.argtypes=[ctypes.c_uint32]
 lib.seccomp_rule_add.argtypes=[ctypes.c_void_p,ctypes.c_uint32,ctypes.c_int,ctypes.c_uint]
 lib.seccomp_load.argtypes=[ctypes.c_void_p];lib.seccomp_release.argtypes=[ctypes.c_void_p]
 ctx=lib.seccomp_init(0x7fff0000)
 if not ctx:raise RuntimeError('Cannot initialize offline mode')
 for op in [b'socket',b'connect',b'sendto',b'sendmsg',b'sendmmsg',b'io_uring_setup']:
  nr=lib.seccomp_syscall_resolve_name(op)
  if nr>=0 and lib.seccomp_rule_add(ctx,0x50000|errno.EPERM,nr,0)!=0:raise RuntimeError('Cannot restrict '+str(op))
 if lib.seccomp_load(ctx)!=0:raise RuntimeError('Cannot enable offline mode')
 lib.seccomp_release(ctx)
 import socket
 try:socket.socket(socket.AF_INET,socket.SOCK_STREAM)
 except PermissionError:pass
 else:raise RuntimeError('Offline test failed')
if __name__=='__main__':lock();print('Network socket creation blocked before ML imports.')
