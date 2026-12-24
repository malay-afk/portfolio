window.EVO_RESULTS = {
  "images": [
    "gradient",
    "disk",
    "checker",
    "rings",
    "still_life"
  ],
  "labels": {
    "gradient": "Asymmetric gradient",
    "disk": "Offset disk",
    "checker": "Periodic checker",
    "rings": "Radial rings",
    "still_life": "Synthetic still life"
  },
  "methods": {
    "studio": "Evo Image Studio"
  },
  "runs": [
    {
      "image": "gradient",
      "method": "studio",
      "seed": 11,
      "mse": 1.5894053550416673e-06,
      "psnr": 57.98765328087007,
      "ssim": 0.9993251569953322,
      "elapsed_seconds": 4.546537115000035,
      "nodes": 39.0,
      "depth": 7.0,
      "evaluations": 20608.0,
      "path": "../experiments/runs/gradient/studio/seed_11",
      "program": {
        "schema_version": 1,
        "kind": "studio-gp",
        "tree": {
          "op": "add",
          "children": [
            {
              "op": "add",
              "children": [
                {
                  "op": "x"
                },
                {
                  "op": "add",
                  "children": [
                    {
                      "op": "add",
                      "children": [
                        {
                          "op": "add",
                          "children": [
                            {
                              "op": "y"
                            },
                            {
                              "op": "x"
                            }
                          ]
                        },
                        {
                          "op": "add",
                          "children": [
                            {
                              "op": "add",
                              "children": [
                                {
                                  "op": "const",
                                  "value": 3.771512099657187
                                },
                                {
                                  "op": "x"
                                }
                              ]
                            },
                            {
                              "op": "x"
                            }
                          ]
                        }
                      ]
                    },
                    {
                      "op": "add",
                      "children": [
                        {
                          "op": "y"
                        },
                        {
                          "op": "x"
                        }
                      ]
                    }
                  ]
                }
              ]
            },
            {
              "op": "add",
              "children": [
                {
                  "op": "add",
                  "children": [
                    {
                      "op": "add",
                      "children": [
                        {
                          "op": "y"
                        },
                        {
                          "op": "mul",
                          "children": [
                            {
                              "op": "x"
                            },
                            {
                              "op": "y"
                            }
                          ]
                        }
                      ]
                    },
                    {
                      "op": "add",
                      "children": [
                        {
                          "op": "x"
                        },
                        {
                          "op": "sub",
                          "children": [
                            {
                              "op": "add",
                              "children": [
                                {
                                  "op": "y"
                                },
                                {
                                  "op": "x"
                                }
                              ]
                            },
                            {
                              "op": "x"
                            }
                          ]
                        }
                      ]
                    }
                  ]
                },
                {
                  "op": "add",
                  "children": [
                    {
                      "op": "x"
                    },
                    {
                      "op": "add",
                      "children": [
                        {
                          "op": "x"
                        },
                        {
                          "op": "add",
                          "children": [
                            {
                              "op": "add",
                              "children": [
                                {
                                  "op": "y"
                                },
                                {
                                  "op": "const",
                                  "value": -3.4671299460119807
                                }
                              ]
                            },
                            {
                              "op": "x"
                            }
                          ]
                        }
                      ]
                    }
                  ]
                }
              ]
            }
          ]
        },
        "scale": 0.02937518911782786,
        "offset": 0.4809841660189855,
        "training_shape": [
          48,
          48
        ]
      }
    },
    {
      "image": "rings",
      "method": "studio",
      "seed": 11,
      "mse": 0.08020994717306472,
      "psnr": 10.957717696897689,
      "ssim": 0.17041397964205585,
      "elapsed_seconds": 4.48862327300003,
      "nodes": 28.0,
      "depth": 7.0,
      "evaluations": 20608.0,
      "path": "../experiments/runs/rings/studio/seed_11",
      "program": {
        "schema_version": 1,
        "kind": "studio-gp",
        "tree": {
          "op": "add",
          "children": [
            {
              "op": "sin",
              "children": [
                {
                  "op": "sin",
                  "children": [
                    {
                      "op": "add",
                      "children": [
                        {
                          "op": "mul",
                          "children": [
                            {
                              "op": "mul",
                              "children": [
                                {
                                  "op": "const",
                                  "value": 14.964423688541537
                                },
                                {
                                  "op": "y"
                                }
                              ]
                            },
                            {
                              "op": "x"
                            }
                          ]
                        },
                        {
                          "op": "x"
                        }
                      ]
                    }
                  ]
                }
              ]
            },
            {
              "op": "min",
              "children": [
                {
                  "op": "sin",
                  "children": [
                    {
                      "op": "sin",
                      "children": [
                        {
                          "op": "add",
                          "children": [
                            {
                              "op": "mul",
                              "children": [
                                {
                                  "op": "const",
                                  "value": -0.6106843505270846
                                },
                                {
                                  "op": "const",
                                  "value": -0.6982341962830514
                                }
                              ]
                            },
                            {
                              "op": "step",
                              "children": [
                                {
                                  "op": "x"
                                }
                              ]
                            }
                          ]
                        }
                      ]
                    }
                  ]
                },
                {
                  "op": "sin",
                  "children": [
                    {
                      "op": "sin",
                      "children": [
                        {
                          "op": "mul",
                          "children": [
                            {
                              "op": "mul",
                              "children": [
                                {
                                  "op": "x"
                                },
                                {
                                  "op": "const",
                                  "value": -0.6982341962830514
                                }
                              ]
                            },
                            {
                              "op": "mul",
                              "children": [
                                {
                                  "op": "const",
                                  "value": 15.535926449451166
                                },
                                {
                                  "op": "y"
                                }
                              ]
                            }
                          ]
                        }
                      ]
                    }
                  ]
                }
              ]
            }
          ]
        },
        "scale": -0.16345971867703424,
        "offset": 0.4886687874467124,
        "training_shape": [
          48,
          48
        ]
      }
    },
    {
      "image": "gradient",
      "method": "studio",
      "seed": 47,
      "mse": 7.639889235855719e-06,
      "psnr": 51.169129378386245,
      "ssim": 0.998807758995315,
      "elapsed_seconds": 4.427050216999987,
      "nodes": 41.0,
      "depth": 7.0,
      "evaluations": 20608.0,
      "path": "../experiments/runs/gradient/studio/seed_47",
      "program": {
        "schema_version": 1,
        "kind": "studio-gp",
        "tree": {
          "op": "add",
          "children": [
            {
              "op": "add",
              "children": [
                {
                  "op": "add",
                  "children": [
                    {
                      "op": "x"
                    },
                    {
                      "op": "x"
                    }
                  ]
                },
                {
                  "op": "add",
                  "children": [
                    {
                      "op": "max",
                      "children": [
                        {
                          "op": "x"
                        },
                        {
                          "op": "add",
                          "children": [
                            {
                              "op": "add",
                              "children": [
                                {
                                  "op": "x"
                                },
                                {
                                  "op": "y"
                                }
                              ]
                            },
                            {
                              "op": "x"
                            }
                          ]
                        }
                      ]
                    },
                    {
                      "op": "add",
                      "children": [
                        {
                          "op": "y"
                        },
                        {
                          "op": "add",
                          "children": [
                            {
                              "op": "x"
                            },
                            {
                              "op": "y"
                            }
                          ]
                        }
                      ]
                    }
                  ]
                }
              ]
            },
            {
              "op": "add",
              "children": [
                {
                  "op": "add",
                  "children": [
                    {
                      "op": "add",
                      "children": [
                        {
                          "op": "x"
                        },
                        {
                          "op": "y"
                        }
                      ]
                    },
                    {
                      "op": "add",
                      "children": [
                        {
                          "op": "x"
                        },
                        {
                          "op": "x"
                        }
                      ]
                    }
                  ]
                },
                {
                  "op": "add",
                  "children": [
                    {
                      "op": "add",
                      "children": [
                        {
                          "op": "add",
                          "children": [
                            {
                              "op": "x"
                            },
                            {
                              "op": "y"
                            }
                          ]
                        },
                        {
                          "op": "add",
                          "children": [
                            {
                              "op": "x"
                            },
                            {
                              "op": "y"
                            }
                          ]
                        }
                      ]
                    },
                    {
                      "op": "min",
                      "children": [
                        {
                          "op": "add",
                          "children": [
                            {
                              "op": "x"
                            },
                            {
                              "op": "x"
                            }
                          ]
                        },
                        {
                          "op": "add",
                          "children": [
                            {
                              "op": "x"
                            },
                            {
                              "op": "y"
                            }
                          ]
                        }
                      ]
                    }
                  ]
                }
              ]
            }
          ]
        },
        "scale": 0.024135815136914634,
        "offset": 0.4899254493464052,
        "training_shape": [
          48,
          48
        ]
      }
    },
    {
      "image": "rings",
      "method": "studio",
      "seed": 47,
      "mse": 0.07878153312335143,
      "psnr": 11.03575571882641,
      "ssim": 0.23214634546103444,
      "elapsed_seconds": 5.2270900049999796,
      "nodes": 29.0,
      "depth": 7.0,
      "evaluations": 20608.0,
      "path": "../experiments/runs/rings/studio/seed_47",
      "program": {
        "schema_version": 1,
        "kind": "studio-gp",
        "tree": {
          "op": "sub",
          "children": [
            {
              "op": "sin",
              "children": [
                {
                  "op": "add",
                  "children": [
                    {
                      "op": "mul",
                      "children": [
                        {
                          "op": "const",
                          "value": 5.480117004083034
                        },
                        {
                          "op": "add",
                          "children": [
                            {
                              "op": "x"
                            },
                            {
                              "op": "mul",
                              "children": [
                                {
                                  "op": "y"
                                },
                                {
                                  "op": "const",
                                  "value": -2.730554260252753
                                }
                              ]
                            }
                          ]
                        }
                      ]
                    },
                    {
                      "op": "x"
                    }
                  ]
                }
              ]
            },
            {
              "op": "sin",
              "children": [
                {
                  "op": "add",
                  "children": [
                    {
                      "op": "mul",
                      "children": [
                        {
                          "op": "const",
                          "value": 5.692956904893972
                        },
                        {
                          "op": "add",
                          "children": [
                            {
                              "op": "mul",
                              "children": [
                                {
                                  "op": "x"
                                },
                                {
                                  "op": "x"
                                }
                              ]
                            },
                            {
                              "op": "mul",
                              "children": [
                                {
                                  "op": "y"
                                },
                                {
                                  "op": "const",
                                  "value": -2.070215597893296
                                }
                              ]
                            }
                          ]
                        }
                      ]
                    },
                    {
                      "op": "mul",
                      "children": [
                        {
                          "op": "add",
                          "children": [
                            {
                              "op": "x"
                            },
                            {
                              "op": "mul",
                              "children": [
                                {
                                  "op": "y"
                                },
                                {
                                  "op": "const",
                                  "value": -2.730554260252753
                                }
                              ]
                            }
                          ]
                        },
                        {
                          "op": "x"
                        }
                      ]
                    }
                  ]
                }
              ]
            }
          ]
        },
        "scale": -0.12204634343351005,
        "offset": 0.4981708285983243,
        "training_shape": [
          48,
          48
        ]
      }
    },
    {
      "image": "still_life",
      "method": "studio",
      "seed": 29,
      "mse": 0.008438836494639041,
      "psnr": 20.73717427638651,
      "ssim": 0.5578674125846174,
      "elapsed_seconds": 3.247894993999978,
      "nodes": 16.0,
      "depth": 7.0,
      "evaluations": 20608.0,
      "path": "../experiments/runs/still_life/studio/seed_29",
      "program": {
        "schema_version": 1,
        "kind": "studio-gp",
        "tree": {
          "op": "sin",
          "children": [
            {
              "op": "mul",
              "children": [
                {
                  "op": "mul",
                  "children": [
                    {
                      "op": "mul",
                      "children": [
                        {
                          "op": "const",
                          "value": -3.3547270573363868
                        },
                        {
                          "op": "step",
                          "children": [
                            {
                              "op": "add",
                              "children": [
                                {
                                  "op": "y"
                                },
                                {
                                  "op": "x"
                                }
                              ]
                            }
                          ]
                        }
                      ]
                    },
                    {
                      "op": "step",
                      "children": [
                        {
                          "op": "y"
                        }
                      ]
                    }
                  ]
                },
                {
                  "op": "min",
                  "children": [
                    {
                      "op": "sin",
                      "children": [
                        {
                          "op": "step",
                          "children": [
                            {
                              "op": "y"
                            }
                          ]
                        }
                      ]
                    },
                    {
                      "op": "y"
                    }
                  ]
                }
              ]
            }
          ]
        },
        "scale": 0.29112661052428657,
        "offset": 0.6908224314093984,
        "training_shape": [
          48,
          48
        ]
      }
    },
    {
      "image": "disk",
      "method": "studio",
      "seed": 29,
      "mse": 0.02590384944805857,
      "psnr": 15.866356926822473,
      "ssim": 0.33289243676198516,
      "elapsed_seconds": 4.120399648999978,
      "nodes": 14.0,
      "depth": 7.0,
      "evaluations": 20608.0,
      "path": "../experiments/runs/disk/studio/seed_29",
      "program": {
        "schema_version": 1,
        "kind": "studio-gp",
        "tree": {
          "op": "sin",
          "children": [
            {
              "op": "sin",
              "children": [
                {
                  "op": "add",
                  "children": [
                    {
                      "op": "mul",
                      "children": [
                        {
                          "op": "add",
                          "children": [
                            {
                              "op": "abs",
                              "children": [
                                {
                                  "op": "x"
                                }
                              ]
                            },
                            {
                              "op": "step",
                              "children": [
                                {
                                  "op": "x"
                                }
                              ]
                            }
                          ]
                        },
                        {
                          "op": "abs",
                          "children": [
                            {
                              "op": "sin",
                              "children": [
                                {
                                  "op": "x"
                                }
                              ]
                            }
                          ]
                        }
                      ]
                    },
                    {
                      "op": "abs",
                      "children": [
                        {
                          "op": "y"
                        }
                      ]
                    }
                  ]
                }
              ]
            }
          ]
        },
        "scale": -1.1165899471953102,
        "offset": 1.0178627685888624,
        "training_shape": [
          48,
          48
        ]
      }
    },
    {
      "image": "checker",
      "method": "studio",
      "seed": 29,
      "mse": 0.12425396368649722,
      "psnr": 9.056897484319173,
      "ssim": 0.012463833408544006,
      "elapsed_seconds": 5.000755638999976,
      "nodes": 33.0,
      "depth": 7.0,
      "evaluations": 20608.0,
      "path": "../experiments/runs/checker/studio/seed_29",
      "program": {
        "schema_version": 1,
        "kind": "studio-gp",
        "tree": {
          "op": "mul",
          "children": [
            {
              "op": "mul",
              "children": [
                {
                  "op": "y"
                },
                {
                  "op": "y"
                }
              ]
            },
            {
              "op": "mul",
              "children": [
                {
                  "op": "mul",
                  "children": [
                    {
                      "op": "mul",
                      "children": [
                        {
                          "op": "mul",
                          "children": [
                            {
                              "op": "sin",
                              "children": [
                                {
                                  "op": "x"
                                }
                              ]
                            },
                            {
                              "op": "sin",
                              "children": [
                                {
                                  "op": "x"
                                }
                              ]
                            }
                          ]
                        },
                        {
                          "op": "mul",
                          "children": [
                            {
                              "op": "x"
                            },
                            {
                              "op": "x"
                            }
                          ]
                        }
                      ]
                    },
                    {
                      "op": "mul",
                      "children": [
                        {
                          "op": "mul",
                          "children": [
                            {
                              "op": "y"
                            },
                            {
                              "op": "y"
                            }
                          ]
                        },
                        {
                          "op": "y"
                        }
                      ]
                    }
                  ]
                },
                {
                  "op": "mul",
                  "children": [
                    {
                      "op": "y"
                    },
                    {
                      "op": "mul",
                      "children": [
                        {
                          "op": "min",
                          "children": [
                            {
                              "op": "mul",
                              "children": [
                                {
                                  "op": "y"
                                },
                                {
                                  "op": "x"
                                }
                              ]
                            },
                            {
                              "op": "mul",
                              "children": [
                                {
                                  "op": "x"
                                },
                                {
                                  "op": "x"
                                }
                              ]
                            }
                          ]
                        },
                        {
                          "op": "mul",
                          "children": [
                            {
                              "op": "x"
                            },
                            {
                              "op": "x"
                            }
                          ]
                        }
                      ]
                    }
                  ]
                }
              ]
            }
          ]
        },
        "scale": 0.815853646885431,
        "offset": 0.500377011641998,
        "training_shape": [
          48,
          48
        ]
      }
    },
    {
      "image": "checker",
      "method": "studio",
      "seed": 11,
      "mse": 0.1192410206037813,
      "psnr": 9.235743154246004,
      "ssim": 0.033398067827133296,
      "elapsed_seconds": 4.675762104,
      "nodes": 33.0,
      "depth": 7.0,
      "evaluations": 20608.0,
      "path": "../experiments/runs/checker/studio/seed_11",
      "program": {
        "schema_version": 1,
        "kind": "studio-gp",
        "tree": {
          "op": "mul",
          "children": [
            {
              "op": "mul",
              "children": [
                {
                  "op": "mul",
                  "children": [
                    {
                      "op": "mul",
                      "children": [
                        {
                          "op": "sin",
                          "children": [
                            {
                              "op": "add",
                              "children": [
                                {
                                  "op": "x"
                                },
                                {
                                  "op": "x"
                                }
                              ]
                            }
                          ]
                        },
                        {
                          "op": "x"
                        }
                      ]
                    },
                    {
                      "op": "mul",
                      "children": [
                        {
                          "op": "mul",
                          "children": [
                            {
                              "op": "mul",
                              "children": [
                                {
                                  "op": "x"
                                },
                                {
                                  "op": "x"
                                }
                              ]
                            },
                            {
                              "op": "mul",
                              "children": [
                                {
                                  "op": "x"
                                },
                                {
                                  "op": "y"
                                }
                              ]
                            }
                          ]
                        },
                        {
                          "op": "y"
                        }
                      ]
                    }
                  ]
                },
                {
                  "op": "sin",
                  "children": [
                    {
                      "op": "mul",
                      "children": [
                        {
                          "op": "mul",
                          "children": [
                            {
                              "op": "add",
                              "children": [
                                {
                                  "op": "x"
                                },
                                {
                                  "op": "x"
                                }
                              ]
                            },
                            {
                              "op": "mul",
                              "children": [
                                {
                                  "op": "x"
                                },
                                {
                                  "op": "y"
                                }
                              ]
                            }
                          ]
                        },
                        {
                          "op": "mul",
                          "children": [
                            {
                              "op": "y"
                            },
                            {
                              "op": "min",
                              "children": [
                                {
                                  "op": "y"
                                },
                                {
                                  "op": "const",
                                  "value": -3.1183582277470423
                                }
                              ]
                            }
                          ]
                        }
                      ]
                    }
                  ]
                }
              ]
            },
            {
              "op": "y"
            }
          ]
        },
        "scale": 0.8894410777543356,
        "offset": 0.5,
        "training_shape": [
          48,
          48
        ]
      }
    },
    {
      "image": "disk",
      "method": "studio",
      "seed": 11,
      "mse": 0.016904650284785834,
      "psnr": 17.7199380927909,
      "ssim": 0.49794002085761757,
      "elapsed_seconds": 4.725814576000005,
      "nodes": 28.0,
      "depth": 7.0,
      "evaluations": 20608.0,
      "path": "../experiments/runs/disk/studio/seed_11",
      "program": {
        "schema_version": 1,
        "kind": "studio-gp",
        "tree": {
          "op": "sin",
          "children": [
            {
              "op": "add",
              "children": [
                {
                  "op": "max",
                  "children": [
                    {
                      "op": "mul",
                      "children": [
                        {
                          "op": "mul",
                          "children": [
                            {
                              "op": "x"
                            },
                            {
                              "op": "x"
                            }
                          ]
                        },
                        {
                          "op": "mul",
                          "children": [
                            {
                              "op": "x"
                            },
                            {
                              "op": "max",
                              "children": [
                                {
                                  "op": "const",
                                  "value": -0.9077554493361532
                                },
                                {
                                  "op": "x"
                                }
                              ]
                            }
                          ]
                        }
                      ]
                    },
                    {
                      "op": "max",
                      "children": [
                        {
                          "op": "mul",
                          "children": [
                            {
                              "op": "y"
                            },
                            {
                              "op": "y"
                            }
                          ]
                        },
                        {
                          "op": "x"
                        }
                      ]
                    }
                  ]
                },
                {
                  "op": "sin",
                  "children": [
                    {
                      "op": "add",
                      "children": [
                        {
                          "op": "max",
                          "children": [
                            {
                              "op": "mul",
                              "children": [
                                {
                                  "op": "y"
                                },
                                {
                                  "op": "y"
                                }
                              ]
                            },
                            {
                              "op": "mul",
                              "children": [
                                {
                                  "op": "y"
                                },
                                {
                                  "op": "const",
                                  "value": -1.857917254655077
                                }
                              ]
                            }
                          ]
                        },
                        {
                          "op": "abs",
                          "children": [
                            {
                              "op": "x"
                            }
                          ]
                        }
                      ]
                    }
                  ]
                }
              ]
            }
          ]
        },
        "scale": -1.100920080050555,
        "offset": 1.2297259184010403,
        "training_shape": [
          48,
          48
        ]
      }
    },
    {
      "image": "still_life",
      "method": "studio",
      "seed": 47,
      "mse": 0.007507482542030777,
      "psnr": 21.245056690402052,
      "ssim": 0.5192684461842964,
      "elapsed_seconds": 3.304563744999996,
      "nodes": 19.0,
      "depth": 7.0,
      "evaluations": 20608.0,
      "path": "../experiments/runs/still_life/studio/seed_47",
      "program": {
        "schema_version": 1,
        "kind": "studio-gp",
        "tree": {
          "op": "abs",
          "children": [
            {
              "op": "add",
              "children": [
                {
                  "op": "add",
                  "children": [
                    {
                      "op": "abs",
                      "children": [
                        {
                          "op": "y"
                        }
                      ]
                    },
                    {
                      "op": "sub",
                      "children": [
                        {
                          "op": "y"
                        },
                        {
                          "op": "const",
                          "value": 1.1285622101589576
                        }
                      ]
                    }
                  ]
                },
                {
                  "op": "min",
                  "children": [
                    {
                      "op": "min",
                      "children": [
                        {
                          "op": "const",
                          "value": 0.3410083462966931
                        },
                        {
                          "op": "y"
                        }
                      ]
                    },
                    {
                      "op": "max",
                      "children": [
                        {
                          "op": "x"
                        },
                        {
                          "op": "add",
                          "children": [
                            {
                              "op": "y"
                            },
                            {
                              "op": "sub",
                              "children": [
                                {
                                  "op": "y"
                                },
                                {
                                  "op": "const",
                                  "value": 1.3572011261972574
                                }
                              ]
                            }
                          ]
                        }
                      ]
                    }
                  ]
                }
              ]
            }
          ]
        },
        "scale": 0.16777743142061394,
        "offset": 0.41944734908262415,
        "training_shape": [
          48,
          48
        ]
      }
    },
    {
      "image": "rings",
      "method": "studio",
      "seed": 29,
      "mse": 0.08119701510801554,
      "psnr": 10.90459935610361,
      "ssim": 0.2078562515729724,
      "elapsed_seconds": 5.762225039000043,
      "nodes": 26.0,
      "depth": 7.0,
      "evaluations": 20608.0,
      "path": "../experiments/runs/rings/studio/seed_29",
      "program": {
        "schema_version": 1,
        "kind": "studio-gp",
        "tree": {
          "op": "sub",
          "children": [
            {
              "op": "min",
              "children": [
                {
                  "op": "sin",
                  "children": [
                    {
                      "op": "sin",
                      "children": [
                        {
                          "op": "mul",
                          "children": [
                            {
                              "op": "const",
                              "value": 12.80750837671667
                            },
                            {
                              "op": "mul",
                              "children": [
                                {
                                  "op": "const",
                                  "value": 12.803013875779639
                                },
                                {
                                  "op": "x"
                                }
                              ]
                            }
                          ]
                        }
                      ]
                    }
                  ]
                },
                {
                  "op": "add",
                  "children": [
                    {
                      "op": "y"
                    },
                    {
                      "op": "abs",
                      "children": [
                        {
                          "op": "x"
                        }
                      ]
                    }
                  ]
                }
              ]
            },
            {
              "op": "sin",
              "children": [
                {
                  "op": "add",
                  "children": [
                    {
                      "op": "mul",
                      "children": [
                        {
                          "op": "const",
                          "value": 10.471437944984208
                        },
                        {
                          "op": "y"
                        }
                      ]
                    },
                    {
                      "op": "sub",
                      "children": [
                        {
                          "op": "mul",
                          "children": [
                            {
                              "op": "const",
                              "value": 11.971560286809124
                            },
                            {
                              "op": "x"
                            }
                          ]
                        },
                        {
                          "op": "abs",
                          "children": [
                            {
                              "op": "min",
                              "children": [
                                {
                                  "op": "y"
                                },
                                {
                                  "op": "x"
                                }
                              ]
                            }
                          ]
                        }
                      ]
                    }
                  ]
                }
              ]
            }
          ]
        },
        "scale": 0.1163307746434433,
        "offset": 0.5161600409884936,
        "training_shape": [
          48,
          48
        ]
      }
    },
    {
      "image": "still_life",
      "method": "studio",
      "seed": 11,
      "mse": 0.007489857557010312,
      "psnr": 21.255264416854004,
      "ssim": 0.555644688339338,
      "elapsed_seconds": 3.747210356000039,
      "nodes": 20.0,
      "depth": 7.0,
      "evaluations": 20608.0,
      "path": "../experiments/runs/still_life/studio/seed_11",
      "program": {
        "schema_version": 1,
        "kind": "studio-gp",
        "tree": {
          "op": "sin",
          "children": [
            {
              "op": "add",
              "children": [
                {
                  "op": "add",
                  "children": [
                    {
                      "op": "step",
                      "children": [
                        {
                          "op": "add",
                          "children": [
                            {
                              "op": "min",
                              "children": [
                                {
                                  "op": "const",
                                  "value": -0.09776933434493679
                                },
                                {
                                  "op": "x"
                                }
                              ]
                            },
                            {
                              "op": "y"
                            }
                          ]
                        }
                      ]
                    },
                    {
                      "op": "y"
                    }
                  ]
                },
                {
                  "op": "max",
                  "children": [
                    {
                      "op": "mul",
                      "children": [
                        {
                          "op": "x"
                        },
                        {
                          "op": "sin",
                          "children": [
                            {
                              "op": "y"
                            }
                          ]
                        }
                      ]
                    },
                    {
                      "op": "abs",
                      "children": [
                        {
                          "op": "sub",
                          "children": [
                            {
                              "op": "const",
                              "value": 0.2374313385285169
                            },
                            {
                              "op": "sin",
                              "children": [
                                {
                                  "op": "y"
                                }
                              ]
                            }
                          ]
                        }
                      ]
                    }
                  ]
                }
              ]
            }
          ]
        },
        "scale": -0.3237741153140727,
        "offset": 0.771001575442587,
        "training_shape": [
          48,
          48
        ]
      }
    },
    {
      "image": "checker",
      "method": "studio",
      "seed": 47,
      "mse": 0.018047423321704493,
      "psnr": 17.435847947026733,
      "ssim": 0.9019350503423373,
      "elapsed_seconds": 3.8992403139999965,
      "nodes": 19.0,
      "depth": 7.0,
      "evaluations": 20608.0,
      "path": "../experiments/runs/checker/studio/seed_47",
      "program": {
        "schema_version": 1,
        "kind": "studio-gp",
        "tree": {
          "op": "sub",
          "children": [
            {
              "op": "sin",
              "children": [
                {
                  "op": "mul",
                  "children": [
                    {
                      "op": "const",
                      "value": 12.015021819940577
                    },
                    {
                      "op": "sub",
                      "children": [
                        {
                          "op": "y"
                        },
                        {
                          "op": "sub",
                          "children": [
                            {
                              "op": "x"
                            },
                            {
                              "op": "const",
                              "value": -1.9633237340857859
                            }
                          ]
                        }
                      ]
                    }
                  ]
                }
              ]
            },
            {
              "op": "sub",
              "children": [
                {
                  "op": "const",
                  "value": 3.011149313710873
                },
                {
                  "op": "sin",
                  "children": [
                    {
                      "op": "mul",
                      "children": [
                        {
                          "op": "const",
                          "value": 12.040155410712476
                        },
                        {
                          "op": "add",
                          "children": [
                            {
                              "op": "y"
                            },
                            {
                              "op": "sub",
                              "children": [
                                {
                                  "op": "x"
                                },
                                {
                                  "op": "const",
                                  "value": -1.9633237340857859
                                }
                              ]
                            }
                          ]
                        }
                      ]
                    }
                  ]
                }
              ]
            }
          ]
        },
        "scale": 0.31906266798728217,
        "offset": 1.460714524621304,
        "training_shape": [
          48,
          48
        ]
      }
    },
    {
      "image": "disk",
      "method": "studio",
      "seed": 47,
      "mse": 0.022314436211190614,
      "psnr": 16.514140814186568,
      "ssim": 0.3462035095023982,
      "elapsed_seconds": 3.357229985999993,
      "nodes": 20.0,
      "depth": 7.0,
      "evaluations": 20608.0,
      "path": "../experiments/runs/disk/studio/seed_47",
      "program": {
        "schema_version": 1,
        "kind": "studio-gp",
        "tree": {
          "op": "sin",
          "children": [
            {
              "op": "add",
              "children": [
                {
                  "op": "abs",
                  "children": [
                    {
                      "op": "min",
                      "children": [
                        {
                          "op": "y"
                        },
                        {
                          "op": "mul",
                          "children": [
                            {
                              "op": "y"
                            },
                            {
                              "op": "y"
                            }
                          ]
                        }
                      ]
                    }
                  ]
                },
                {
                  "op": "abs",
                  "children": [
                    {
                      "op": "sub",
                      "children": [
                        {
                          "op": "mul",
                          "children": [
                            {
                              "op": "add",
                              "children": [
                                {
                                  "op": "x"
                                },
                                {
                                  "op": "const",
                                  "value": 0.8224720120720395
                                }
                              ]
                            },
                            {
                              "op": "const",
                              "value": -0.2590270495290485
                            }
                          ]
                        },
                        {
                          "op": "min",
                          "children": [
                            {
                              "op": "add",
                              "children": [
                                {
                                  "op": "const",
                                  "value": -0.11812948290022629
                                },
                                {
                                  "op": "const",
                                  "value": 0.8224720120720395
                                }
                              ]
                            },
                            {
                              "op": "x"
                            }
                          ]
                        }
                      ]
                    }
                  ]
                }
              ]
            }
          ]
        },
        "scale": -0.9501867298415116,
        "offset": 1.0255956231031884,
        "training_shape": [
          48,
          48
        ]
      }
    },
    {
      "image": "gradient",
      "method": "studio",
      "seed": 29,
      "mse": 1.5894053550416681e-06,
      "psnr": 57.98765328087007,
      "ssim": 0.9993251569953306,
      "elapsed_seconds": 4.023798433999957,
      "nodes": 31.0,
      "depth": 7.0,
      "evaluations": 20608.0,
      "path": "../experiments/runs/gradient/studio/seed_29",
      "program": {
        "schema_version": 1,
        "kind": "studio-gp",
        "tree": {
          "op": "add",
          "children": [
            {
              "op": "add",
              "children": [
                {
                  "op": "add",
                  "children": [
                    {
                      "op": "add",
                      "children": [
                        {
                          "op": "x"
                        },
                        {
                          "op": "y"
                        }
                      ]
                    },
                    {
                      "op": "add",
                      "children": [
                        {
                          "op": "x"
                        },
                        {
                          "op": "add",
                          "children": [
                            {
                              "op": "add",
                              "children": [
                                {
                                  "op": "x"
                                },
                                {
                                  "op": "y"
                                }
                              ]
                            },
                            {
                              "op": "add",
                              "children": [
                                {
                                  "op": "x"
                                },
                                {
                                  "op": "x"
                                }
                              ]
                            }
                          ]
                        }
                      ]
                    }
                  ]
                },
                {
                  "op": "add",
                  "children": [
                    {
                      "op": "y"
                    },
                    {
                      "op": "mul",
                      "children": [
                        {
                          "op": "y"
                        },
                        {
                          "op": "x"
                        }
                      ]
                    }
                  ]
                }
              ]
            },
            {
              "op": "add",
              "children": [
                {
                  "op": "add",
                  "children": [
                    {
                      "op": "x"
                    },
                    {
                      "op": "y"
                    }
                  ]
                },
                {
                  "op": "add",
                  "children": [
                    {
                      "op": "x"
                    },
                    {
                      "op": "add",
                      "children": [
                        {
                          "op": "y"
                        },
                        {
                          "op": "add",
                          "children": [
                            {
                              "op": "x"
                            },
                            {
                              "op": "x"
                            }
                          ]
                        }
                      ]
                    }
                  ]
                }
              ]
            }
          ]
        },
        "scale": 0.029375189117827855,
        "offset": 0.4899254493464052,
        "training_shape": [
          48,
          48
        ]
      }
    }
  ]
};
