#!/usr/bin/env python3
"""
Analyze GeoJSON files to find Iruma River (入間川) geometry features.
"""

import json
import os
from pathlib import Path

def analyze_geojson(filepath):
    """
    Analyze a GeoJSON file for 入間川 features.
    Returns list of features that mention 入間川.
    """
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
    except (json.JSONDecodeError, IOError) as e:
        return f"ERROR: {e}"

    results = []

    # Handle FeatureCollection
    if data.get('type') == 'FeatureCollection':
        features = data.get('features', [])
    # Handle Feature
    elif data.get('type') == 'Feature':
        features = [data]
    else:
        return results

    for idx, feature in enumerate(features):
        props = feature.get('properties', {})
        geometry = feature.get('geometry', {})

        # Check if any property contains 入間川
        iruma_found = False
        matching_props = {}

        for key, value in props.items():
            if isinstance(value, str) and '入間川' in value:
                iruma_found = True
                matching_props[key] = value

        if iruma_found:
            geom_type = geometry.get('type', 'Unknown')
            coords = geometry.get('coordinates', [])

            # Format first coordinates for display
            first_coords = None
            if geom_type == 'Point':
                first_coords = coords[:2] if len(coords) >= 2 else coords
            elif geom_type == 'LineString':
                first_coords = coords[0] if coords else None
            elif geom_type == 'MultiLineString':
                first_coords = coords[0][0] if coords and coords[0] else None
            elif geom_type == 'Polygon':
                first_coords = coords[0][0] if coords and coords[0] else None
            elif geom_type == 'MultiPolygon':
                first_coords = coords[0][0][0] if coords and coords[0] and coords[0][0] else None

            results.append({
                'feature_index': idx,
                'geometry_type': geom_type,
                'matching_properties': matching_props,
                'first_coordinates': first_coords,
                'coordinate_count': len(coords) if geom_type in ['LineString', 'Polygon'] else 'N/A'
            })

    return results

def main():
    """Main analysis function."""
    files_to_check = [
        '00_基盤情報.geojson',
        '01_01_防災リスク_浸水想定.geojson',
        '01_02_防災リスク_避難所.geojson',
        '01_05_緑地農地の現況.geojson',
        '02_02_交通ネットワーク方針.geojson',
        '02_03_緑水景観方針.geojson',
        '03_00_6地域_全体.geojson',
        '03_01_入間川地域.geojson',
        '03_04_奥富地域.geojson',
        '03_06_水富地域.geojson',
        '04_01_下川原地区.geojson',
    ]

    print("=" * 80)
    print("IRUMA RIVER (入間川) GEOMETRY ANALYSIS")
    print("=" * 80)

    files_with_iruma = []

    for filename in files_to_check:
        filepath = os.path.join(os.getcwd(), filename)

        if not os.path.exists(filepath):
            print(f"\n[SKIP] {filename} - File not found")
            continue

        results = analyze_geojson(filepath)

        if isinstance(results, str):  # Error message
            print(f"\n[ERROR] {filename}")
            print(f"  {results}")
        elif results:
            files_with_iruma.append(filename)
            print(f"\n[FOUND] {filename}")
            print(f"  Number of 入間川 features: {len(results)}")

            for result in results:
                print(f"\n  Feature #{result['feature_index']}:")
                print(f"    Geometry Type: {result['geometry_type']}")
                print(f"    Matching Properties:")
                for key, value in result['matching_properties'].items():
                    print(f"      - {key}: {value}")
                print(f"    First Coordinates: {result['first_coordinates']}")
                if result['coordinate_count'] != 'N/A':
                    print(f"    Total Coordinate Points: {result['coordinate_count']}")
        else:
            print(f"\n[NOT FOUND] {filename} - No 入間川 features found")

    print("\n" + "=" * 80)
    print("SUMMARY")
    print("=" * 80)
    print(f"Files containing 入間川 features: {len(files_with_iruma)}")
    if files_with_iruma:
        for f in files_with_iruma:
            print(f"  - {f}")
    else:
        print("  None found")

if __name__ == '__main__':
    main()
