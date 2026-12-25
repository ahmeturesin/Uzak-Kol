"""chiaki-ng kaynağını UzakKol olarak uyarlar.  Kullanım: python3 -I patch.py <chiaki-ng klasörü>"""
import pathlib, sys

root = pathlib.Path(sys.argv[1]) / "android"
main = root / "app/src/main"
pkg = main / "java/com/metallic/chiaki"

def sub(path, old, new, count=1):
    text = path.read_text(encoding="utf-8")
    if text.count(old) != count:
        sys.exit(f"{path}: beklenen metin bulunamadı: {old!r}")
    path.write_text(text.replace(old, new), encoding="utf-8")

gradle = root / "app/build.gradle"
sub(gradle, 'applicationId "com.metallic.chiaki"', 'applicationId "io.github.uzakkol"')
sub(gradle, "minSdk 24", 'minSdk 26\n        ndk { abiFilters "arm64-v8a", "armeabi-v7a" }')

strings = main / "res/values/strings.xml"
sub(strings, ">Chiaki<", ">UzakKol<")
sub(strings, ">Chiaki 千秋<", ">UzakKol<")

manifest = main / "AndroidManifest.xml"
sub(manifest, "com.metallic.chiaki.fileprovider", "io.github.uzakkol.fileprovider")
sub(manifest, 'android:banner="@mipmap/atv_banner"', 'android:banner="@drawable/uk_icon"')
for f in pkg.rglob("*.kt"):
    t = f.read_text(encoding="utf-8")
    if "com.metallic.chiaki.fileprovider" in t:
        f.write_text(t.replace("com.metallic.chiaki.fileprovider", "io.github.uzakkol.fileprovider"), encoding="utf-8")

# Özgün simge
(main / "res/drawable/uk_icon.xml").write_text('''<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="108dp" android:height="108dp" android:viewportWidth="108" android:viewportHeight="108">
    <path android:fillColor="#12343B" android:pathData="M0,0h108v108h-108z"/>
    <path android:fillColor="#F2A65A" android:pathData="M40,34 L78,54 L40,74 Z"/>
</vector>
''', encoding="utf-8")
for name in ("ic_launcher", "ic_launcher_round"):
    (main / f"res/mipmap-anydpi-v26/{name}.xml").write_text('''<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">
    <background android:drawable="@android:color/black"/>
    <foreground android:drawable="@drawable/uk_icon"/>
</adaptive-icon>
''', encoding="utf-8")

# Kontrolcü desteği
inp = pkg / "session/StreamInput.kt"

# DualSense Edge: Android 10 (API 29) altında yok say
sub(inp, "	fun dispatchKeyEvent(event: KeyEvent): Boolean\n	{\n", """	private var edgeWarned = false

	private fun isBlockedEdge(device: InputDevice?): Boolean
	{
		if(device == null || device.vendorId != 0x054c || device.productId != 0x0df2 || android.os.Build.VERSION.SDK_INT >= 29)
			return false
		if(!edgeWarned)
		{
			edgeWarned = true
			android.widget.Toast.makeText(context, "DualSense Edge için Android 10 veya üzeri gerekir", android.widget.Toast.LENGTH_LONG).show()
		}
		return true
	}

	// Android 12 öncesinde Sony kolları genel HID düzeniyle gelebilir (tetikler RX/RY ekseninde)
	private fun isRawSony(device: InputDevice?): Boolean =
		device != null && device.vendorId == 0x054c && android.os.Build.VERSION.SDK_INT < 31
			&& device.getMotionRange(MotionEvent.AXIS_RX) != null
			&& device.getMotionRange(MotionEvent.AXIS_LTRIGGER) == null
			&& device.getMotionRange(MotionEvent.AXIS_BRAKE) == null

	private fun remapRawKey(code: Int): Int = when(code)
	{
		KeyEvent.KEYCODE_BUTTON_A -> KeyEvent.KEYCODE_BUTTON_X // kare
		KeyEvent.KEYCODE_BUTTON_B -> KeyEvent.KEYCODE_BUTTON_A // çarpı
		KeyEvent.KEYCODE_BUTTON_C -> KeyEvent.KEYCODE_BUTTON_B // daire
		KeyEvent.KEYCODE_BUTTON_X -> KeyEvent.KEYCODE_BUTTON_Y // üçgen
		KeyEvent.KEYCODE_BUTTON_Y -> KeyEvent.KEYCODE_BUTTON_L1
		KeyEvent.KEYCODE_BUTTON_Z -> KeyEvent.KEYCODE_BUTTON_R1
		KeyEvent.KEYCODE_BUTTON_L1 -> KeyEvent.KEYCODE_BUTTON_L2
		KeyEvent.KEYCODE_BUTTON_R1 -> KeyEvent.KEYCODE_BUTTON_R2
		KeyEvent.KEYCODE_BUTTON_L2 -> KeyEvent.KEYCODE_BUTTON_SELECT
		KeyEvent.KEYCODE_BUTTON_R2 -> KeyEvent.KEYCODE_BUTTON_START
		KeyEvent.KEYCODE_BUTTON_SELECT -> KeyEvent.KEYCODE_BUTTON_THUMBL
		KeyEvent.KEYCODE_BUTTON_START -> KeyEvent.KEYCODE_BUTTON_THUMBR
		KeyEvent.KEYCODE_BUTTON_THUMBL -> KeyEvent.KEYCODE_UNKNOWN // dokunmatik yüzey tıklaması
		else -> code
	}

	fun dispatchKeyEvent(event: KeyEvent): Boolean
	{
		if(isBlockedEdge(event.device))
			return false
		val keyCode = if(isRawSony(event.device)) remapRawKey(event.keyCode) else event.keyCode
""")
sub(inp, "when(event.keyCode)", "when(keyCode)", 2)

sub(inp, "			return false\n		fun Float.signedAxis()", "			return false\n		if(isBlockedEdge(event.device))\n			return false\n		fun Float.signedAxis()")
sub(inp, """		motionControllerState.l2State = event.getAxisValue(MotionEvent.AXIS_LTRIGGER).unsignedAxis()
		motionControllerState.r2State = event.getAxisValue(MotionEvent.AXIS_RTRIGGER).unsignedAxis()
""", """		val raw = isRawSony(event.device)
		fun trigger(axis: Int, rawAxis: Int) =
			(if(raw) (event.getAxisValue(rawAxis) + 1f) / 2f else event.getAxisValue(axis)).unsignedAxis()
		motionControllerState.l2State = trigger(MotionEvent.AXIS_LTRIGGER, MotionEvent.AXIS_RX)
		motionControllerState.r2State = trigger(MotionEvent.AXIS_RTRIGGER, MotionEvent.AXIS_RY)
""")
print("UzakKol yaması uygulandı.")
