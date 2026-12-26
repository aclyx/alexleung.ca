# Operating lever and coupling yoke

## The forked lever

The [loose parts and assembly photos](https://post.smzdm.com/p/az667xpr/) show both guide slots in one bent lever. Follow the continuous face from the pusher past both slots to the two prongs around the pawl. Revision 72 models that face as a single plate with rounded rectangular slots. The pawl still moves independently.

In **Exploded → Operating lever**, the stud and the socket under the prongs lift with the plate. The pusher shoe stays under the train bridge. Both guide screws stay still as the lever moves during a press.

![The operating lever and exposed guide seats before and after revision 72](evidence/72-operating-lever.png)

## The split end of the coupling yoke

Compare the [fitted yoke](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/47/47/j/o1080086415760513245.jpg), the [detached yoke](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/57/1f/j/o1080060715760513403.jpg) and the [open seat on the bridge](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/41/94/j/o1080086415760513406.jpg). The slotted fitting remains in the split end beside the balance. The larger retaining screw at the other end is a separate part.

In **Exploded → Cam and clutch**, the fitting lifts with the yoke. In operation, the yoke turns around the stationary fitting. The model keeps the top of the head 0.013 mm below the face of the split end. The seat sits slightly below the striped deck. The photos show which pieces come away together. The height of the head, the hidden stud and socket, and the exact curves of the prongs are estimates.

![Split end and round pivot seat before and after revision 72](evidence/72-coupling-yoke.png)

## The bridge by the balance

The striped surface now extends from the circular side port to the pivot seat. The edge follows the curve of the balance well. Removing the overlapping strips eliminates the raised step and the small angular cut beside the port.

![Forked tip and bridge edge before and after revision 72](evidence/72-prongs-and-bridge.png)

## Rechecking the model

The comparisons use the same camera for each pair of views of revisions 71 and 72. The verifier checks the open slots, both prongs, the exposed bridge and the exploded layers for the stud, shoe and pivot. The clearance checks cover the guide screws, cam contacts and separation of the layers.

```sh
yarn moonwatch:build
yarn moonwatch:verify
python3 scripts/moonwatch/evidence/operating_guides.py
python3 scripts/moonwatch/evidence/cam_flanks.py /tmp/tooth.csv /tmp/follower.csv
python3 scripts/moonwatch/evidence/axial_stack.py
```
