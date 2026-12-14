for(const item of parts)bind(item.node);
cache.clear();
const sunDepth=new T.MeshDepthMaterial({side:T.DoubleSide});
function bakeShadow(){
 scene.overrideMaterial=sunDepth;renderer.setRenderTarget(shadow);renderer.render(scene,lightCam);
 scene.overrideMaterial=null;renderer.setRenderTarget(null);
}
