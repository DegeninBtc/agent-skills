// Preserve the card on devices that have a browser but no available WebGL context.
// The face stays on its three.js plane. The CSS transform comes from the same camera matrix as P.
function makeRenderer(cv){
  if(cv.getContext('webgl2',{antialias:true,alpha:true})||cv.getContext('webgl',{antialias:true,alpha:true})){
    return new THREE.WebGLRenderer({canvas:cv,antialias:true,alpha:true});
  }
  const mat=new THREE.Matrix4();
  Object.assign(cv.style,{width:PXW+'px',height:PXH+'px',transformOrigin:'0 0',borderRadius:'.035px',boxShadow:'0px 7px 0 '+CFG.edge+', -12px 26px 45px #102e3759'});
  cv.style.borderRadius=PXW*.035+'px';
  cv.width=PXW;cv.height=PXH;
  let last=-1;
  return {setPixelRatio(){},setClearColor(){},shadowMap:{},capabilities:{getMaxAnisotropy:()=>1},setSize(){},
    render(scene,cam){
      scene.updateMatrixWorld(true);
      const tex=scene.children[0].children[0].material[0].map;
      if(tex.version!==last){cv.getContext('2d').drawImage(tex.image,0,0);last=tex.version}
      const obj=new THREE.Matrix4().set(0,CH/PXH,0,XA,CW/PXW,0,0,-YL,0,0,1,0,0,0,0,1);
      const W=WIN.w/2,Hh=WIN.h/2;
      mat.set(W,0,0,W,0,-Hh,0,Hh,0,0,1,0,0,0,0,1);
      mat.multiply(cam.projectionMatrix).multiply(cam.matrixWorldInverse).multiply(obj);
      const coeff=mat.elements.map(v=>v/mat.elements[15]);
      cv.style.transform='matrix3d('+coeff.join(',')+')';
    }};
}
