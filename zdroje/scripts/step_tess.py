"""Tessellate a STEP assembly, keep assembly path names. usage: step_tess.py IN.step OUT.pkl"""
import sys, time, pickle, numpy as np
from OCP.STEPCAFControl import STEPCAFControl_Reader
from OCP.TDocStd import TDocStd_Document
from OCP.TCollection import TCollection_ExtendedString
from OCP.XCAFDoc import XCAFDoc_DocumentTool
from OCP.TDF import TDF_Label
from OCP.collections import Sequence_TDF_Label as TDF_LabelSequence
from OCP.TDataStd import TDataStd_Name
from OCP.IFSelect import IFSelect_RetDone
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_FACE, TopAbs_REVERSED
from OCP.TopoDS import TopoDS
from OCP.BRep import BRep_Tool
from OCP.TopLoc import TopLoc_Location
from OCP.Interface import Interface_Static

t0 = time.time()
src, out = sys.argv[1], sys.argv[2]
Interface_Static.SetCVal_s("read.step.codepage", "CP1250")
doc = TDocStd_Document(TCollection_ExtendedString("doc"))
r = STEPCAFControl_Reader(); r.SetNameMode(True)
assert r.ReadFile(src) == IFSelect_RetDone
print("read", time.time() - t0, flush=True)
r.Transfer(doc)
print("transfer", time.time() - t0, flush=True)
st = XCAFDoc_DocumentTool.ShapeTool_s(doc.Main())

def name(lab):
    a = TDataStd_Name()
    if lab.FindAttribute(TDataStd_Name.GetID_s(), a):
        return a.Get().ToExtString()
    return "?"

parts = []  # (path, V, F)
def mesh_shape(shape, path):
    BRepMesh_IncrementalMesh(shape, 8.0, False, 0.5, True)
    V, F, off = [], [], 0
    ex = TopExp_Explorer(shape, TopAbs_FACE)
    while ex.More():
        f = TopoDS.Face(ex.Current()); loc = TopLoc_Location()
        tri = BRep_Tool.Triangulation_s(f, loc)
        if tri is not None:
            tr = loc.Transformation()
            n = tri.NbNodes()
            pts = np.array([[p.X(), p.Y(), p.Z()] for p in (tri.Node(i).Transformed(tr) for i in range(1, n + 1))])
            tris = np.array([tri.Triangle(i).Get() for i in range(1, tri.NbTriangles() + 1)]) - 1
            if f.Orientation() == TopAbs_REVERSED: tris = tris[:, [0, 2, 1]]
            V.append(pts); F.append(tris + off); off += n
        ex.Next()
    if V: parts.append((path, np.vstack(V).astype(np.float32), np.vstack(F).astype(np.int32)))

def walk(lab, loc, path):
    if st.IsReference_s(lab):
        ref = TDF_Label(); st.GetReferredShape_s(lab, ref)
        walk(ref, loc.Multiplied(st.GetLocation_s(lab)), path + [name(lab)])
        return
    if st.IsAssembly_s(lab):
        comps = TDF_LabelSequence(); st.GetComponents_s(lab, comps, False)
        for i in range(1, comps.Length() + 1):
            walk(comps.Value(i), loc, path)
        return
    shp = st.GetShape_s(lab).Moved(loc)
    mesh_shape(shp, path + [name(lab)])
    if len(parts) % 50 == 0: print(len(parts), "parts", time.time() - t0, flush=True)

roots = TDF_LabelSequence(); st.GetFreeShapes(roots)
for i in range(1, roots.Length() + 1):
    walk(roots.Value(i), TopLoc_Location(), [name(roots.Value(i))])
pickle.dump(parts, open(out, "wb"))
print("done", len(parts), sum(len(p[2]) for p in parts), "tris", time.time() - t0, flush=True)
