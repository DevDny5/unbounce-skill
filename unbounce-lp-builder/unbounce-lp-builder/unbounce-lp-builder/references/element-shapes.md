# Element JSON shapes (copied from a real Unbounce Classic export, builder v6.x)

These are the exact shapes the builder accepts. Add NO keys that are not shown here. If a shape is missing for what you need, ask the user for a reference export that contains it.

## lp-pom-root

```json
{
 "id": "lp-pom-root",
 "type": "lp-pom-root",
 "name": "Page Root",
 "containerId": null,
 "style": {
  "background": {
   "backgroundColor": "eee"
  },
  "defaults": {
   "linkDecoration": "none",
   "color": "000",
   "linkColor": "0000ff"
  },
  "newBackground": {
   "type": "solidColor",
   "solidColor": {
    "bgColor": "eee"
   },
   "gradient": {
    "baseColor": "eee"
   }
  }
 },
 "geometry": {
  "position": "relative",
  "margin": "auto",
  "contentWidth": 1240,
  "visible": true,
  "scale": 1,
  "padding": {
   "top": 0
  }
 },
 "breakpoints": {
  "mobile": {
   "geometry": {
    "visible": true,
    "contentWidth": 320
   },
   "style": {
    "background": {
     "imageFixed": false
    },
    "newBackground": {
     "solidColor": {},
     "gradient": {}
    }
   },
   "confirmationViewed": false
  }
 },
 "confirmationViewed": false,
 "mainPagePublishedUrl": "http://unbouncepages.com/first-institute-crystal-lake/",
 "grid": {
  "showGrid": false
 }
}
```

## lp-pom-block

```json
{
 "name": "Hero-sec",
 "style": {
  "background": {
   "fillType": "solid",
   "backgroundColor": "fff",
   "image": {
    "uuid": "<asset-uuid>",
    "unique_url": "/assets/<uuid>/<8hex>-<name>",
    "content_url": "/assets/<uuid>/<base>.original.<ext>?<ts>",
    "content_content_type": "image/png",
    "name": "<file name>",
    "content_file_size": 0,
    "size": {
     "width": 0,
     "height": 0
    }
   },
   "backgroundRepeat": "no-repeat",
   "backgroundPosition": "center center",
   "imageFixed": false,
   "imageStretched": true,
   "imageAboveColor": false,
   "opacity": 0
  },
  "newBackground": {
   "type": "image",
   "solidColor": {},
   "image": {
    "image": {
     "uuid": "<asset-uuid>",
     "unique_url": "/assets/<uuid>/<8hex>-<name>",
     "content_url": "/assets/<uuid>/<base>.original.<ext>?<ts>",
     "content_content_type": "image/png",
     "name": "<file name>",
     "content_file_size": 0,
     "size": {
      "width": 0,
      "height": 0
     }
    }
   },
   "pattern": {
    "image": {
     "uuid": "<asset-uuid>",
     "unique_url": "/assets/<uuid>/<8hex>-<name>",
     "content_url": "/assets/<uuid>/<base>.original.<ext>?<ts>",
     "content_content_type": "image/png",
     "name": "<file name>",
     "content_file_size": 0,
     "size": {
      "width": 0,
      "height": 0
     }
    }
   }
  }
 },
 "geometry": {
  "position": "relative",
  "margin": {
   "left": "auto",
   "right": "auto",
   "bottom": 0
  },
  "offset": {
   "left": 0,
   "top": 0
  },
  "borderLocation": "outside",
  "borderApply": {
   "top": true,
   "right": false,
   "bottom": true,
   "left": false
  },
  "backgroundImageApply": true,
  "savedBorderState": {
   "left": false,
   "right": false
  },
  "fitWidthToPage": true,
  "size": {
   "width": 1240,
   "height": 828
  },
  "visible": true,
  "scale": 1
 },
 "containerId": "lp-pom-root",
 "breakpoints": {
  "mobile": {
   "geometry": {
    "visible": true,
    "size": {
     "width": 320,
     "height": 1457
    }
   },
   "style": {
    "background": {
     "imageFixed": false
    }
   },
   "grid": {
    "columns": 6,
    "rowHeight": 24,
    "xGap": 12,
    "yGap": 12,
    "padding": {
     "top": 36,
     "right": 12,
     "bottom": 36,
     "left": 12
    }
   }
  }
 },
 "id": "lp-pom-block-11",
 "type": "lp-pom-block",
 "grid": {
  "columns": 24,
  "rowHeight": 24,
  "xGap": 12,
  "yGap": 12,
  "padding": {
   "top": 56,
   "right": 80,
   "bottom": 56,
   "left": 80
  },
  "snapToGrid": false
 }
}
```

## lp-pom-box

```json
{
 "name": "Outer",
 "style": {
  "background": {
   "backgroundColor": "fff",
   "opacity": 100
  },
  "newBackground": {
   "type": "solidColor",
   "solidColor": {}
  },
  "border": {
   "style": "none"
  },
  "effect": {
   "enabledTypes": [
    "none"
   ],
   "opacity": 25,
   "color": "000000",
   "offset": {
    "left": 0,
    "top": 4
   },
   "blurRadius": 4
  }
 },
 "geometry": {
  "position": "absolute",
  "offset": {
   "left": 0,
   "top": 0
  },
  "size": {
   "width": 1240,
   "height": 100
  },
  "borderLocation": "inside",
  "borderApply": {
   "top": true,
   "right": true,
   "bottom": true,
   "left": true
  },
  "layout": null,
  "visible": true,
  "scale": 1,
  "zIndex": 1
 },
 "containerId": "lp-pom-block-14",
 "breakpoints": {
  "mobile": {
   "geometry": {
    "visible": true,
    "size": {
     "width": 320,
     "height": 100
    }
   },
   "style": {
    "background": {
     "imageFixed": false
    }
   }
  }
 },
 "id": "lp-pom-box-15",
 "type": "lp-pom-box"
}
```

## lp-pom-text

```json
{
 "name": "Text 2",
 "betterLineHeight": true,
 "style": {
  "background": {
   "backgroundColor": "fff",
   "opacity": 0
  },
  "newBackground": {
   "type": "solidColor",
   "solidColor": {}
  },
  "effect": {
   "enabledTypes": [
    "none"
   ],
   "opacity": 25,
   "color": "000000",
   "offset": {
    "left": 0,
    "top": 4
   },
   "blurRadius": 4
  }
 },
 "geometry": {
  "position": "absolute",
  "offset": {
   "left": 32,
   "top": 0.5
  },
  "size": {
   "width": 246,
   "height": 29
  },
  "borderLocation": "outside",
  "verticalAlign": "baseline",
  "visible": true,
  "scale": 1,
  "minSize": {
   "width": 20,
   "height": 0
  },
  "zIndex": 14
 },
 "content": {
  "text": "<p><span style='font-weight: 400; font-family: \"Open Sans\"; font-size: 20px; color: rgb(227, 236, 255); letter-spacing: 0px; font-style: normal;'>Real Clinical Externship</span></p>",
  "valid": true,
  "errors": [],
  "fonts": [
   "\"Open Sans\""
  ]
 },
 "breakpoints": {
  "mobile": {
   "geometry": {
    "scale": 0.9,
    "visible": true,
    "offset": {
     "left": 30,
     "top": 2.5
    },
    "size": {
     "height": 29
    }
   },
   "style": {
    "background": {
     "imageFixed": false
    }
   }
  }
 },
 "containerId": "lp-pom-box-26",
 "id": "lp-pom-text-28",
 "type": "lp-pom-text"
}
```

## lp-pom-image

```json
{
 "name": "Image 1",
 "geometry": {
  "position": "absolute",
  "offset": {
   "top": 25.5,
   "left": 20
  },
  "size": {
   "width": 259,
   "height": 49
  },
  "borderLocation": "outside",
  "maintainAR": true,
  "transform": {
   "offset": {
    "left": 0,
    "top": 0
   },
   "size": {
    "width": 259,
    "height": 49
   }
  },
  "visible": true,
  "scale": 1,
  "zIndex": 3
 },
 "style": {
  "effect": {
   "enabledTypes": [
    "none"
   ],
   "opacity": 25,
   "color": "000000",
   "offset": {
    "left": 0,
    "top": 4
   },
   "blurRadius": 4
  },
  "background": {
   "backgroundColor": "ffffff",
   "opacity": 0
  }
 },
 "action": {
  "type": "url"
 },
 "containerId": "lp-pom-box-16",
 "content": {
  "asset": {
   "uuid": "<asset-uuid>",
   "unique_url": "/assets/<uuid>/<8hex>-<name>",
   "content_url": "/assets/<uuid>/<base>.original.<ext>?<ts>",
   "content_content_type": "image/png",
   "name": "<file name>",
   "content_file_size": 0,
   "size": {
    "width": 0,
    "height": 0
   }
  },
  "target": "_self"
 },
 "lightboxSize": {
  "width": 840,
  "height": 480
 },
 "breakpoints": {
  "mobile": {
   "geometry": {
    "visible": true,
    "size": {
     "width": 220,
     "height": 42
    },
    "transform": {
     "size": {
      "width": 220,
      "height": 42
     }
    },
    "offset": {
     "left": 0,
     "top": 29
    }
   },
   "style": {
    "background": {
     "imageFixed": false
    }
   }
  }
 },
 "id": "lp-pom-image-17",
 "type": "lp-pom-image"
}
```

## lp-pom-button

```json
{
 "name": "Button 1",
 "content": {
  "label": "(815) 459-3500"
 },
 "style": {
  "fontSize": 19,
  "fontWeight": 600,
  "fontFamily": "Open Sans",
  "textShadow": false,
  "highlight": true,
  "fillType": "solid",
  "autoGradient": true,
  "effect": {
   "enabledTypes": [
    "none"
   ],
   "opacity": 25,
   "color": "000000",
   "offset": {
    "left": 0,
    "top": 4
   },
   "blurRadius": 4
  },
  "up": {
   "backgroundColor": "ff6d00",
   "opacity": 100,
   "gradient": {
    "from": "ff6d00",
    "to": "e63000",
    "type": "custom-gradient"
   },
   "color": "fff",
   "border": {
    "style": "none"
   },
   "savedBackgroundColor": "ff6d00"
  },
  "hover": {
   "auto": true
  },
  "active": {
   "auto": true
  },
  "background": {
   "backgroundColor": "ffffff",
   "opacity": 0
  },
  "textStyles": {
   "strong": false
  },
  "fontStyle": "normal"
 },
 "geometry": {
  "position": "absolute",
  "offset": {
   "left": 970,
   "top": 20
  },
  "size": {
   "width": 250,
   "height": 60
  },
  "borderLocation": "inside",
  "cornerRadius": 100,
  "visible": true,
  "scale": 1,
  "zIndex": 4
 },
 "action": {
  "type": "phone",
  "url": "",
  "target": "_self",
  "phoneNumber": "8154593500"
 },
 "containerId": "lp-pom-box-16",
 "lightboxSize": {
  "width": 840,
  "height": 480
 },
 "breakpoints": {
  "mobile": {
   "geometry": {
    "visible": true,
    "size": {
     "width": 55,
     "height": 55
    },
    "offset": {
     "left": 260,
     "top": 22.5
    }
   },
   "style": {
    "background": {
     "imageFixed": false
    }
   },
   "computations": {
    "labelHeight": 69
   }
  }
 },
 "computations": {
  "labelHeight": 23
 },
 "id": "lp-pom-button-18",
 "type": "lp-pom-button"
}
```

## lp-pom-form

```json
{
 "name": "Form 1",
 "style": {
  "label": {
   "font": {
    "size": 18,
    "family": "Arial, sans-serif",
    "weight": 400,
    "style": "normal",
    "textStyles": {
     "strong": false
    }
   },
   "color": "0e2960",
   "centerAlign": true
  },
  "cbxlabel": {
   "font": {
    "size": 13,
    "family": "arial",
    "weight": 400,
    "style": "normal"
   },
   "color": "000"
  },
  "field": {
   "innerShadow": false,
   "backgroundColor": "fff",
   "color": "000"
  },
  "background": {
   "backgroundColor": "ffffff",
   "opacity": 0
  }
 },
 "geometry": {
  "position": "absolute",
  "offset": {
   "left": 30,
   "top": 146.11111450195312
  },
  "size": {
   "width": 430,
   "height": 350
  },
  "label": {
   "calculatedWidth": 0,
   "margin": {
    "bottom": 4,
    "right": 12
   },
   "alignment": "top"
  },
  "field": {
   "height": 48,
   "width": 100,
   "groupWidth": 100,
   "margin": {
    "bottom": 18
   },
   "fontSize": 15,
   "cornerRadius": 5,
   "border": {
    "color": "bbbbbb",
    "style": "solid",
    "width": 1
   }
  },
  "buttonPlacement": "manual",
  "progressBarPlacement": "auto",
  "visible": true,
  "scale": 1,
  "zIndex": 25
 },
 "content": {
  "submitButtonText": "Submit",
  "confirmAction": "modal",
  "confirmMessage": "Thank you!",
  "passParams": false,
  "buttonId": "lp-pom-button-40",
  "previousButtonId": null,
  "nextButtonId": null,
  "progressBarId": null,
  "fields": [
   {
    "name": "First Name",
    "id": "first_name",
    "placeholder": "",
    "type": "text",
    "lpType": "single-line-text",
    "show": {
     "phone": false,
     "email": false
    },
    "validations": {
     "required": true
    },
    "uuid": "f306c1eb-fa82-4021-bec2-a92de1d53674"
   },
   {
    "name": "Last Name",
    "id": "last_name",
    "placeholder": "",
    "type": "text",
    "lpType": "single-line-text",
    "show": {
     "phone": false,
     "email": false
    },
    "validations": {
     "required": true
    },
    "uuid": "003a334f-5ff7-4011-abdc-92d961ba299f"
   },
   {
    "name": "Email",
    "placeholder": "",
    "id": "email",
    "type": "text",
    "lpType": "email",
    "show": {
     "phone": false,
     "email": true
    },
    "validations": {
     "required": true,
     "email": true
    },
    "uuid": "5ef9962c-b734-4456-9551-3280dbf490d5"
   },
   {
    "name": "Phone Number",
    "id": "phone_number",
    "placeholder": "",
    "type": "text",
    "lpType": "single-line-text",
    "validationType": "north-american",
    "show": {
     "phone": true,
     "email": false
    },
    "validations": {
     "required": true,
     "phone": true
    },
    "uuid": "bd1ca36e-2675-4680-8d41-75525f1070aa"
   }
  ],
  "steps": [
   {
    "uuid": "73f89ad4-498d-4d75-9a03-003229125d26",
    "fieldUUIDs": [
     "f306c1eb-fa82-4021-bec2-a92de1d53674",
     "003a334f-5ff7-4011-abdc-92d961ba299f",
     "5ef9962c-b734-4456-9551-3280dbf490d5",
     "bd1ca36e-2675-4680-8d41-75525f1070aa"
    ]
   }
  ],
  "confirmTarget": "",
  "confirmationPage": "a-form_confirmation.html",
  "confirmationPageSize": {
   "desktop": {
    "height": 180,
    "width": 512
   },
   "mobile": {
    "height": 180,
    "width": 240
   }
  }
 },
 "containerId": "lp-pom-box-37",
 "lightboxSize": {
  "width": 840,
  "height": 480
 },
 "breakpoints": {
  "mobile": {
   "geometry": {
    "visible": true,
    "size": {
     "width": 275,
     "height": 342
    },
    "offset": {
     "left": 20,
     "top": 106.11111450195312
    }
   },
   "style": {
    "background": {
     "imageFixed": false
    },
    "label": {
     "font": {
      "size": 16
     }
    }
   },
   "publishedStyles": [
    {
     "selector": "#container_first_name",
     "top": 0,
     "left": 0,
     "width": 275,
     "height": 72
    },
    {
     "selector": ".lp-pom-form-field .ub-input-item.single.form_elem_first_name",
     "top": 22,
     "left": 0,
     "width": 275,
     "height": 50
    },
    {
     "selector": "#label_first_name",
     "top": 0,
     "left": 0,
     "width": 275,
     "height": 18
    },
    {
     "selector": "#container_last_name",
     "top": 90,
     "left": 0,
     "width": 275,
     "height": 72
    },
    {
     "selector": ".lp-pom-form-field .ub-input-item.single.form_elem_last_name",
     "top": 22,
     "left": 0,
     "width": 275,
     "height": 50
    },
    {
     "selector": "#label_last_name",
     "top": 0,
     "left": 0,
     "width": 275,
     "height": 18
    }
   ]
  }
 },
 "publishedStyles": [
  {
   "selector": "#container_first_name",
   "top": 0,
   "left": 0,
   "width": 430,
   "height": 74
  },
  {
   "selector": ".lp-pom-form-field .ub-input-item.single.form_elem_first_name",
   "top": 24,
   "left": 0,
   "width": 430,
   "height": 50
  },
  {
   "selector": "#label_first_name",
   "top": 0,
   "left": 0,
   "width": 430,
   "height": 20
  },
  {
   "selector": "#container_last_name",
   "top": 92,
   "left": 0,
   "width": 430,
   "height": 74
  },
  {
   "selector": ".lp-pom-form-field .ub-input-item.single.form_elem_last_name",
   "top": 24,
   "left": 0,
   "width": 430,
   "height": 50
  },
  {
   "selector": "#label_last_name",
   "top": 0,
   "left": 0,
   "width": 430,
   "height": 20
  }
 ],
 "id": "lp-pom-form-39",
 "type": "lp-pom-form"
}
```

## lp-code

```json
{
 "name": "Custom HTML 1",
 "geometry": {
  "position": "absolute",
  "offset": {
   "left": 20,
   "top": 177.5556640625
  },
  "size": {
   "width": 1200,
   "height": 650
  },
  "visible": true,
  "scale": 1,
  "zIndex": 106
 },
 "content": {
  "type": null,
  "html": "<div class=\"testimonial-slider\">\n          <div class=\"testimonial-item\">\n            <div class=\"video-wrapper\">\n              <video controls>\n                <source\n                  src=\"https:// ...<truncated>",
  "valid": true
 },
 "containerId": "lp-pom-block-196",
 "breakpoints": {
  "mobile": {
   "geometry": {
    "visible": true,
    "size": {
     "width": 320,
     "height": 480
    },
    "offset": {
     "left": 0,
     "top": 99.5556640625
    }
   },
   "style": {
    "background": {
     "imageFixed": false
    }
   }
  }
 },
 "style": {
  "background": {
   "backgroundColor": "ffffff",
   "opacity": 0
  }
 },
 "id": "lp-code-198",
 "type": "lp-code"
}
```

## lp-stylesheet

```json
{
 "name": "Globle",
 "containerId": null,
 "placement": "body:after",
 "content": {
  "type": null,
  "html": "<style>\n  html{\n  scroll-behavior:smooth;\n  }\n  #lp-pom-box-15 {\n    position: fixed;\n    width: 100%;\n    z-index: 9999;\n}\n  #lp-pom-box-16 {\n    left: 50%;\n    transform: translateX(-50%);\n}\n  /*cal ...<truncated>",
  "valid": true
 },
 "breakpoints": {},
 "id": "lp-stylesheet-32",
 "type": "lp-stylesheet"
}
```

## lp-script

```json
{
 "name": "Slider",
 "containerId": null,
 "placement": "body:after",
 "content": {
  "type": null,
  "html": " <script src=\"https://code.jquery.com/jquery-3.6.0.min.js\"></script>\n\n    <script src=\"https://cdn.jsdelivr.net/npm/slick-carousel@1.8.1/slick/slick.min.js\"></script>\n<script>\n\n$(document).ready(funct ...<truncated>",
  "valid": true
 },
 "breakpoints": {},
 "id": "lp-script-209",
 "type": "lp-script"
}
```
