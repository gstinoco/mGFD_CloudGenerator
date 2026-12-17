# Examples Gallery

The `/examples` gallery ships 12 geographical water-body domains with source images, boundary contour CSVs, generated cloud CSVs, and PNG cloud previews under `static/examples/`.

<figure class="mgfd-figure mgfd-screenshot" markdown="block">
![Examples Gallery page](../assets/screenshots/examples_gallery.png)
<figcaption>Examples gallery displaying geographical study domains with direct downloads and viewer links.</figcaption>
</figure>

## Built-in lake datasets

| Lake / Sea | Regions | Cloud Nodes | Files in `static/examples/` |
|---|---:|---:|---|
| Lake Balkhash | 6 | 7,495 | `Balkhash.png`, `Balkhash_contours.csv`, `Balkhash_cloud.csv` |
| Caspian Sea | 1 | 18,116 | `Caspio.png`, `Caspio_contours.csv`, `Caspio_cloud.csv` |
| Lake Catemaco | 3 | 27,136 | `Catemaco.png`, `Catemaco_contours.csv`, `Catemaco_cloud.csv` |
| Lake Huron | 8 | 10,665 | `Huron.png`, `Huron_contours.csv`, `Huron_cloud.csv` |
| Lake Ladoga | 1 | 19,792 | `Ladoga.png`, `Ladoga_contours.csv`, `Ladoga_cloud.csv` |
| Lake Malawi | 2 | 10,707 | `Malawi.png`, `Malawi_contours.csv`, `Malawi_cloud.csv` |
| Lake Pátzcuaro | 7 | 7,328 | `Patzcuaro.png`, `Patzcuaro_contours.csv`, `Patzcuaro_cloud.csv` |
| Lake Poopó | 2 | 8,765 | `Poopo.png`, `Poopo_contours.csv`, `Poopo_cloud.csv` |
| Santa María del Oro | 1 | 9,091 | `Santa_Maria_del_Oro.png`, `Santa_Maria_del_Oro_contours.csv`, `Santa_Maria_del_Oro_cloud.csv` |
| Lake Titicaca | 11 | 15,368 | `Titicaca.png`, `Titicaca_contours.csv`, `Titicaca_cloud.csv` |
| Lake Yuriria | 4 | 8,740 | `Yuriria.png`, `Yuriria_contours.csv`, `Yuriria_cloud.csv` |
| Lake Zirahuén | 2 | 7,096 | `Zirahuen.png`, `Zirahuen_contours.csv`, `Zirahuen_cloud.csv` |

A minimal contour fixture (`example_1_contour.csv`) is also available for quick tests in `CloudGenerator`.

## Direct inspection links

Every example card includes a **View** button pointing to `/viewer?example=<name>_cloud.csv`. From `CloudViewer`, clicking **Calculate Neighbors** carries the same `?example=` parameter over to `/neighbors?example=<name>_cloud.csv`, allowing regional k-neighbor verification without manual file uploads.
