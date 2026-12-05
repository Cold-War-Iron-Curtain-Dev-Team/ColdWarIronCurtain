# Event-picture builder that reuses the frame the mod's existing 210x176 event
# pictures share. Run with Windows PowerShell 5.1 (powershell.exe).
#   -Mode template : derive the frame from every picture that has the same
#                    outline as -Ref, write tpl.bin + preview PNGs
#   -Mode compose  : place a photo in the frame and write a PNG
param(
  [string]$Mode = 'template',
  [string]$Dir, [string]$Ref, [string]$Work,
  [string]$Photo, [string]$Out,
  [double]$Fx = 0.5, [double]$Fy = 0.5, [double]$Zoom = 1.0,
  [double]$Contrast = 1.0, [double]$Bright = 0.0
)
Add-Type -ReferencedAssemblies System.Drawing -TypeDefinition @'
using System;
using System.IO;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.Drawing.Imaging;
using System.Runtime.InteropServices;
using System.Collections.Generic;

public static class EvPic {
  public const int W = 210, H = 176;

  public static byte[] Load(string path, out int w, out int h) {
    using (var src = new Bitmap(path)) {
      w = src.Width; h = src.Height;
      using (var bmp = src.Clone(new Rectangle(0, 0, w, h), PixelFormat.Format32bppArgb)) {
        var d = bmp.LockBits(new Rectangle(0, 0, w, h), ImageLockMode.ReadOnly, PixelFormat.Format32bppArgb);
        var buf = new byte[w * h * 4];
        Marshal.Copy(d.Scan0, buf, 0, buf.Length);
        bmp.UnlockBits(d);
        return buf; // BGRA
      }
    }
  }

  public static void Save(byte[] bgra, int w, int h, string path) {
    using (var bmp = new Bitmap(w, h, PixelFormat.Format32bppArgb)) {
      var d = bmp.LockBits(new Rectangle(0, 0, w, h), ImageLockMode.WriteOnly, PixelFormat.Format32bppArgb);
      Marshal.Copy(bgra, 0, d.Scan0, bgra.Length);
      bmp.UnlockBits(d);
      bmp.Save(path, ImageFormat.Png);
    }
  }

  static string Sig(byte[] b) {
    ulong hsh = 1469598103934665603UL;
    for (int i = 0; i < W * H; i++) { hsh ^= (ulong)(b[i * 4 + 3] > 127 ? 1 : 0); hsh *= 1099511628211UL; }
    return hsh.ToString("x16");
  }

  // Returns a text report. Writes work\tpl.bin : per pixel base B,G,R, alpha, weight (0-255).
  public static string Template(string dir, string refFile, string work) {
    int w, h;
    var rf = Load(refFile, out w, out h);
    if (w != W || h != H) return "reference is not 210x176";
    string sig = Sig(rf);
    int n = W * H;
    var mn = new byte[n * 4]; var mx = new byte[n * 4];
    for (int i = 0; i < n * 4; i++) { mn[i] = 255; mx[i] = 0; }
    int used = 0, seen = 0;
    foreach (var f in Directory.GetFiles(dir, "*.png", SearchOption.AllDirectories)) {
      byte[] b;
      try { b = Load(f, out w, out h); } catch { continue; }
      if (w != W || h != H) continue;
      seen++;
      if (Sig(b) != sig) continue;
      used++;
      for (int i = 0; i < n * 4; i++) { if (b[i] < mn[i]) mn[i] = b[i]; if (b[i] > mx[i]) mx[i] = b[i]; }
    }
    // range per pixel
    var r = new int[n]; var hist = new int[256];
    for (int i = 0; i < n; i++) {
      int a = Math.Max(mx[i * 4] - mn[i * 4], Math.Max(mx[i * 4 + 1] - mn[i * 4 + 1], mx[i * 4 + 2] - mn[i * 4 + 2]));
      r[i] = a; if (a > 128) hist[a]++;
    }
    int tot = 0; for (int i = 0; i < 256; i++) tot += hist[i];
    int acc = 0, R = 255;
    for (int i = 0; i < 256; i++) { acc += hist[i]; if (acc >= tot / 2) { R = i; break; } } // median range of photo pixels
    var tpl = new byte[n * 5];
    var prevW = new byte[n * 4]; var prevB = new byte[n * 4];
    int alphaVar = 0, photoPx = 0, edgePx = 0, framePx = 0;
    for (int i = 0; i < n; i++) {
      double wt = Math.Min(1.0, r[i] / (double)R);
      if (wt >= 0.93) wt = 1.0;
      if (wt <= 0.03) wt = 0.0;
      byte alpha = mx[i * 4 + 3];
      if (mx[i * 4 + 3] - mn[i * 4 + 3] > 2) alphaVar++;
      if (alpha == 0) wt = 0.0;
      for (int c = 0; c < 3; c++) {
        double bs = wt >= 1.0 ? 0.0 : (wt <= 0.0 ? mn[i * 4 + c] : Math.Max(0.0, mn[i * 4 + c]));
        tpl[i * 5 + c] = (byte)Math.Round(bs);
        prevB[i * 4 + c] = tpl[i * 5 + c];
      }
      tpl[i * 5 + 3] = alpha;
      tpl[i * 5 + 4] = (byte)Math.Round(wt * 255);
      prevB[i * 4 + 3] = wt >= 1.0 ? (byte)0 : alpha;
      byte g = tpl[i * 5 + 4];
      prevW[i * 4] = g; prevW[i * 4 + 1] = g; prevW[i * 4 + 2] = g; prevW[i * 4 + 3] = 255;
      if (wt >= 1.0) photoPx++; else if (wt > 0.0) edgePx++; else if (alpha > 0) framePx++;
    }
    File.WriteAllBytes(Path.Combine(work, "tpl.bin"), tpl);
    Save(prevW, W, H, Path.Combine(work, "tpl_weight.png"));
    Save(prevB, W, H, Path.Combine(work, "tpl_frame.png"));
    return "210x176 pictures seen: " + seen + "; sharing the reference outline: " + used + "; median photo range " + R +
           "; photo px " + photoPx + ", edge px " + edgePx + ", frame px " + framePx + ", pixels whose alpha varies " + alphaVar;
  }

  public static string Compose(string work, string photo, string outPng, double fx, double fy, double zoom, double contrast, double bright) {
    var tpl = File.ReadAllBytes(Path.Combine(work, "tpl.bin"));
    int n = W * H;
    // corners of the photo area from the weight map
    double best1 = 1e9, best2 = -1e9, best3 = -1e9, best4 = 1e9;
    PointF ul = new PointF(), lr = new PointF(), ur = new PointF(), ll = new PointF();
    for (int y = 0; y < H; y++) for (int x = 0; x < W; x++) {
      if (tpl[(y * W + x) * 5 + 4] < 128) continue;
      if (x + y < best1) { best1 = x + y; ul = new PointF(x, y); }
      if (x + y > best2) { best2 = x + y; lr = new PointF(x, y); }
      if (x - y > best3) { best3 = x - y; ur = new PointF(x, y); }
      if (x - y < best4) { best4 = x - y; ll = new PointF(x, y); }
    }
    // grow the quad about its centre so that the edge pixels are covered too
    float cx = (ul.X + lr.X + ur.X + ll.X) / 4f, cy = (ul.Y + lr.Y + ur.Y + ll.Y) / 4f;
    Func<PointF, PointF> grow = p => { float dx = p.X - cx, dy = p.Y - cy; float len = (float)Math.Sqrt(dx * dx + dy * dy); float k = (len + 3.5f) / len; return new PointF(cx + dx * k + 0.5f, cy + dy * k + 0.5f); };
    PointF gUL = grow(ul), gUR = grow(ur), gLL = grow(ll);
    double qw = Math.Sqrt(Math.Pow(gUR.X - gUL.X, 2) + Math.Pow(gUR.Y - gUL.Y, 2));
    double qh = Math.Sqrt(Math.Pow(gLL.X - gUL.X, 2) + Math.Pow(gLL.Y - gUL.Y, 2));
    double angle = Math.Atan2(gUR.Y - gUL.Y, gUR.X - gUL.X) * 180.0 / Math.PI;
    var canvas = new byte[n * 4];
    using (var src = new Bitmap(photo))
    using (var bmp = new Bitmap(W, H, PixelFormat.Format32bppArgb)) {
      double aspect = qw / qh;
      double sw = src.Width, sh = src.Height;
      double cw = sw, ch = sw / aspect;
      if (ch > sh) { ch = sh; cw = sh * aspect; }
      cw /= zoom; ch /= zoom;
      double x0 = fx * sw - cw / 2, y0 = fy * sh - ch / 2;
      x0 = Math.Max(0, Math.Min(sw - cw, x0)); y0 = Math.Max(0, Math.Min(sh - ch, y0));
      using (var g = Graphics.FromImage(bmp)) {
        g.Clear(Color.FromArgb(0, 0, 0, 0));
        g.InterpolationMode = InterpolationMode.HighQualityBicubic;
        g.PixelOffsetMode = PixelOffsetMode.HighQuality;
        g.SmoothingMode = SmoothingMode.HighQuality;
        float c = (float)contrast, t = (float)(0.5 * (1 - contrast) + bright);
        var cm = new ColorMatrix(new float[][] {
          new float[] { 0.299f * c, 0.299f * c, 0.299f * c, 0, 0 },
          new float[] { 0.587f * c, 0.587f * c, 0.587f * c, 0, 0 },
          new float[] { 0.114f * c, 0.114f * c, 0.114f * c, 0, 0 },
          new float[] { 0, 0, 0, 1, 0 },
          new float[] { t, t, t, 0, 1 } });
        using (var ia = new ImageAttributes()) {
          ia.SetColorMatrix(cm);
          ia.SetWrapMode(WrapMode.TileFlipXY);
          g.DrawImage(src, new PointF[] { gUL, gUR, gLL }, new RectangleF((float)x0, (float)y0, (float)cw, (float)ch), GraphicsUnit.Pixel, ia);
        }
      }
      var d = bmp.LockBits(new Rectangle(0, 0, W, H), ImageLockMode.ReadOnly, PixelFormat.Format32bppArgb);
      Marshal.Copy(d.Scan0, canvas, 0, canvas.Length);
      bmp.UnlockBits(d);
    }
    var o = new byte[n * 4];
    int uncovered = 0;
    // unit vectors of the photo area, to tell its interior from its edge
    double exx = ur.X - ul.X, exy = ur.Y - ul.Y, eyx = ll.X - ul.X, eyy = ll.Y - ul.Y;
    double lx = Math.Sqrt(exx * exx + exy * exy), ly = Math.Sqrt(eyx * eyx + eyy * eyy);
    exx /= lx; exy /= lx; eyx /= ly; eyy /= ly;
    for (int i = 0; i < n; i++) {
      double wt = tpl[i * 5 + 4] / 255.0;
      int px = i % W, py = i / W;
      double uu = (px - ul.X) * exx + (py - ul.Y) * exy, vv = (px - ul.X) * eyx + (py - ul.Y) * eyy;
      bool interior = uu > 3 && uu < lx - 3 && vv > 3 && vv < ly - 3;
      if (interior) wt = 1.0; // a fixed blemish inside the photo area is not part of the frame
      if (wt > 0 && canvas[i * 4 + 3] < 250) uncovered++;
      for (int c = 0; c < 3; c++) {
        double v = (interior ? 0 : tpl[i * 5 + c]) + wt * canvas[i * 4 + c];
        o[i * 4 + c] = (byte)Math.Max(0, Math.Min(255, Math.Round(v)));
      }
      o[i * 4 + 3] = tpl[i * 5 + 3];
    }
    Save(o, W, H, outPng);
    return "corners UL " + ul + " UR " + ur + " LL " + ll + " LR " + lr + "; tilt " + angle.ToString("0.00") + " deg; photo area " + qw.ToString("0.0") + "x" + qh.ToString("0.0") + "; uncovered photo pixels " + uncovered;
  }

  public static void Enlarge(string inPng, string outPng, int k) {
    using (var src = new Bitmap(inPng))
    using (var bmp = new Bitmap(src.Width * k, src.Height * k, PixelFormat.Format32bppArgb))
    using (var g = Graphics.FromImage(bmp)) {
      g.Clear(Color.FromArgb(255, 96, 110, 96));
      g.InterpolationMode = InterpolationMode.NearestNeighbor;
      g.PixelOffsetMode = PixelOffsetMode.Half;
      g.DrawImage(src, 0, 0, src.Width * k, src.Height * k);
      bmp.Save(outPng, ImageFormat.Png);
    }
  }
}
'@
if ($Mode -eq 'template') { [EvPic]::Template($Dir, $Ref, $Work) }
elseif ($Mode -eq 'compose') { [EvPic]::Compose($Work, $Photo, $Out, $Fx, $Fy, $Zoom, $Contrast, $Bright) }
elseif ($Mode -eq 'enlarge') { [EvPic]::Enlarge($Photo, $Out, 3) }
