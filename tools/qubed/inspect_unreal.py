import unreal,json,traceback
from pathlib import Path
OUT=Path(__file__).resolve().parents[2] / 'work/qubed/current'
OUT.mkdir(parents=True,exist_ok=True)
def export(o,n):
 t=unreal.AssetExportTask();t.object=o;t.filename=str(OUT/(n+'.t3d'));t.exporter=unreal.ObjectExporterT3D();t.automated=True;t.prompt=False;t.replace_identical=True
 return unreal.Exporter.run_asset_export_task(t)
def component(c):
 d={'name':c.get_name(),'class':c.get_class().get_name()}
 for prop in ['relative_location','relative_rotation','relative_scale3d','box_extent']:
  try:d[prop]=str(c.get_editor_property(prop))
  except Exception:pass
 try:
  m=c.get_editor_property('static_mesh')
  if m:d['mesh']=m.get_path_name();d['mesh_bounds']=str(m.get_bounding_box())
 except Exception:pass
 try:d['world_transform']=str(c.get_world_transform());d['world_bounds']=str(unreal.SystemLibrary.get_component_bounds(c))
 except Exception:pass
 return d
try:
 report={'project':unreal.Paths.project_dir(),'engine':unreal.SystemLibrary.get_engine_version(),'blueprints':{},'actors':[]}
 paths=['/Game/QUBED/Interaction/Table/BP_CalibrationRoot','/Game/QUBED/Interaction/Table/BP_CalibrationManager','/Game/QUBED/Interaction/QR_Code/Gravity/BP_QRCube_G','/Game/QUBED/Interaction/QR_Code/Energy/BP_QRCube_E','/Game/QUBED/Interaction/QR_Code/Session/BP_DemoSessionManager']
 ss=unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem);lib=unreal.SubobjectDataBlueprintFunctionLibrary
 for path in paths:
  bp=unreal.load_asset(path);assert bp,path
  export(unreal.get_default_object(bp.generated_class()),bp.get_name()+'_defaults')
  for g in unreal.BlueprintEditorLibrary.list_graphs(bp):export(g,bp.get_name()+'__'+g.get_name())
  cs=[]
  for h in ss.k2_gather_subobject_data_for_blueprint(bp):
   d=lib.get_data(h);o=lib.get_object_for_blueprint(d,bp)
   if isinstance(o,unreal.SceneComponent):cs.append(component(o))
  report['blueprints'][path]=cs
 unreal.EditorLoadingAndSavingUtils.load_map('/Game/ConferenceDemo_Laboratory')
 for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
  if 'Calibration' in a.get_class().get_name():
   export(a,a.get_name()+'_placed')
   report['actors'].append({'name':a.get_name(),'class':a.get_class().get_path_name(),'transform':str(a.get_actor_transform()),'components':[component(c) for c in a.get_components_by_class(unreal.SceneComponent)]})
 report['world_to_meters']=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_world_settings().get_editor_property('world_to_meters')
 (OUT/'audit.json').write_text(json.dumps(report,indent=2))
except Exception:
 (OUT/'error.txt').write_text(traceback.format_exc());raise

