from pathlib import Path
import sys,json
ROOT=Path(__file__).resolve().parent;sys.path.insert(0,str(ROOT/'python_deps'))
import vtk
OUT=ROOT/'figures';OUT.mkdir(exist_ok=True)
mesh=json.load(open(ROOT/'cad/meshes.json'))
COL={'Al':(.57,.65,.72),'Steel':(.22,.27,.32),'Spring':(.75,.49,.19),'Polymer':(.08,.39,.46),'Rubber':(.09,.12,.14),'Sensor':(.20,.27,.35)}
def actor(m,mode):
 pts=vtk.vtkPoints()
 for p in m['vertices']:pts.InsertNextPoint(*p)
 cells=vtk.vtkCellArray()
 for t in m['triangles']:
  cells.InsertNextCell(3)
  for i in t:cells.InsertCellPoint(i)
 poly=vtk.vtkPolyData();poly.SetPoints(pts);poly.SetPolys(cells)
 norm=vtk.vtkPolyDataNormals();norm.SetInputData(poly);norm.SetFeatureAngle(50);norm.SplittingOn();norm.ConsistencyOn();norm.Update()
 mapper=vtk.vtkPolyDataMapper();mapper.SetInputConnection(norm.GetOutputPort())
 a=vtk.vtkActor();a.SetMapper(mapper);p=a.GetProperty();p.SetColor(*COL[m['material']]);p.SetInterpolationToPhong();p.SetAmbient(.20);p.SetDiffuse(.73);p.SetSpecular(.27);p.SetSpecularPower(35)
 if mode=='exploded':a.SetPosition(0,0,{'fixed':38,'normal':15,'x_carriage':-5,'y_carriage':-23,'tilt_x':-42,'tilt_xy':-60}[m['module']])
 return a
for mode in ['assembly','exploded']:
 ren=vtk.vtkRenderer();ren.SetBackground(1,1,1);ren.AutomaticLightCreationOff()
 for m in mesh:ren.AddActor(actor(m,mode))
 for pos,inten in [((150,-200,260),.85),((-200,-60,100),.55),((40,200,180),.60)]:
  l=vtk.vtkLight();l.SetLightTypeToSceneLight();l.SetPosition(*pos);l.SetFocalPoint(0,0,55);l.SetIntensity(inten);ren.AddLight(l)
 cam=ren.GetActiveCamera();cam.SetPosition(190,-260,190);cam.SetFocalPoint(0,0,55 if mode=='assembly' else 45);cam.SetViewUp(0,0,1);cam.ParallelProjectionOn();ren.ResetCamera();cam.Zoom(1.05)
 win=vtk.vtkRenderWindow();win.SetOffScreenRendering(1);win.SetSize(2200,2400);win.SetMultiSamples(8);win.AddRenderer(ren);win.Render()
 cap=vtk.vtkWindowToImageFilter();cap.SetInput(win);cap.SetInputBufferTypeToRGB();cap.ReadFrontBufferOff();cap.Update()
 writer=vtk.vtkPNGWriter();writer.SetFileName(str(OUT/('cad_'+mode+'.png')));writer.SetInputConnection(cap.GetOutputPort());writer.Write();win.Finalize();print(mode,flush=True)
