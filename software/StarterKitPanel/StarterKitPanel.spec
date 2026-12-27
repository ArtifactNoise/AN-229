a = Analysis(['starterkit_panel.py'], datas=[('icon.ico', '.')], excludes=['PIL','numpy','cv2','pypdf'])
# Npcapの部品は同梱しない（利用するPCに入っているものを使う）
a.binaries = [b for b in a.binaries if b[0].lower() not in ('wpcap.dll', 'packet.dll')]
exe = EXE(PYZ(a.pure), a.scripts, a.binaries, a.datas, name='StarterKitPanel', console=False, icon='icon.ico', version='version_info.txt', upx=False)
