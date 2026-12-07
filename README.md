# Dataset Onboarding Process Architecture

## 1. Objective

The platform allows datasets from different sources and with different structures to be incorporated into a geospatial data catalog. To achieve this, it inspects the source data, proposes how to adapt it to a logical data model, and executes the transformation and ingestion processes after the user has reviewed and approved the relevant decisions.

> **AI analyzes and proposes; the platform validates and executes; the user retains control over the decisions.**

The original file remains unchanged throughout the entire process.

## 2. Process Overview

```mermaid
flowchart TD
    A[User provides a dataset] --> B[Preliminary inspection]
    B --> C{Does the layer have homogeneous geometry?}
    C -- Yes / Tabular --> E[Analysis against logical models]
    C -- No --> D[Proposal to split by geometry type]
    D --> F{Does the user approve?}
    F -- No --> X[Stop and notify the user]
    F -- Yes --> G[Generate homogeneous datasets]
    G --> E
    E --> H[AI recommends a logical model]
    H --> I{Does the user confirm?}
    I -- No --> J[Review selection or request clarification]
    J --> E
    I -- Yes --> K[AI proposes the data adaptation]
    K --> L[User reviews and approves]
    L --> M[Transformation and validation]
    M --> N{Is the result valid?}
    N -- No --> Y[Report errors and stop]
    N -- Yes --> O[Prepare destination table]
    O --> P[Ingestion into PostgreSQL / PostGIS]
    P --> Q[Register metadata and traceability]
    Q --> R[Dataset incorporated into the catalog]
```

If a source contains multiple independent layers, each layer can follow the process separately. If a heterogeneous layer is split by geometry type with the user's approval, each resulting dataset continues as an independent dataset while preserving its provenance relationship with the original.

## 3. Process Stages

### 3.1. Dataset Reception

The user provides the file they want to incorporate. The platform preserves the original and works on a copy, a temporary representation, or a read stream.

### 3.2. Preliminary Inspection

Before AI analysis, the platform performs a technical inspection to identify:

- File format and structure.
- Available layers, when the format supports multiple layers.
- Field names and detected data types.
- Number of records.
- Coordinate Reference System (CRS), when available.
- Geometry type or types present.
- Distribution of records by geometry type.
- Geometric homogeneity of each layer.

This stage describes how the data is organized but does not yet attempt to infer its thematic meaning.

#### Handling Heterogeneous Geometries

The platform works with homogeneous spatial layers. If a layer contains different geometry types, it proposes splitting it into homogeneous datasets.

- **If the user accepts:** independent datasets are generated for each geometry type, and each one continues through the process separately.
- **If the user rejects:** the process stops, and the user is informed that the platform cannot incorporate the layer without spatial homogeneity.

Geometric separation does not imply thematic classification. Splitting points and polygons does not mean that the platform has determined what they represent.

### 3.3. Logical Model Analysis and Selection

Using the information gathered during the inspection, the platform prepares the context for the AI to analyze the dataset against the catalog of logical models.

The AI can recommend an existing model, indicate that no suitable model has been found, propose creating a new model or version, or request additional information if there is insufficient context.

The proposal is presented to the user. The logical model is neither selected nor definitively created without their confirmation.

### 3.4. Data Adaptation Proposal

Once the target logical model has been confirmed, the AI analyzes the source structure and proposes how the data should be adapted. The proposal may include:

- Mapping between source and destination fields.
- Field renaming.
- Data type conversions.
- Destination fields with no corresponding source field.
- Source fields that will not be used.
- Proposed handling of null or missing values.
- CRS transformation, when necessary.
- Warnings or uncertainties requiring review.

Source field names do not necessarily have to match those defined in the logical model. Field mapping is based on their meaning and the available information, rather than on literal name matching.

The AI generates a proposal; the user reviews and approves it before any transformation is executed.

### 3.5. Transformation and Validation

The transformation service receives the original dataset or its temporary representation, the target logical model definition, and the approved adaptation proposal.

It applies the authorized transformations and generates a dataset prepared for ingestion. Its responsibilities include:

- Adapting field names and field mappings.
- Converting data types when the conversion is defined and valid.
- Applying the approved rules for handling null values.
- Reprojecting geometries when the source and destination CRS differ.
- Validating the resulting structure and data types.
- Checking the compatibility of the geometry type with the destination.
- Validating geometries and coordinates.
- Ensuring that the result complies with the destination definition.

Geometric validation considers, depending on the geometry type, aspects such as empty geometries, polygon rings, self-intersections, and geometric structure.

Coordinate checks focus on technical consistency with the declared CRS: finite values, dimensionality, ranges, and reasonable units. They can detect suspicious values, but cannot independently prove that the CRS has been correctly declared or interpret the actual geographic context of each feature.

Errors that prevent compatibility from being guaranteed block ingestion. Suspicious situations that are not conclusive may instead be reported as warnings.

The original file is never modified.

### 3.6. Destination Structure Preparation

Once the transformed result has passed validation, the platform prepares the corresponding physical table in PostgreSQL or PostGIS.

The structure is created according to the approved logical definition, including fields, data types, constraints and, for vector data, the geometry column with its corresponding geometry type and CRS.

Table creation is a separate operation from transformation and ingestion.

### 3.7. Data Ingestion

The ingestion service receives the transformed dataset and the destination definition. Its responsibilities are:

- Performing a final defensive compatibility check.
- Inserting records into the destination table, preferably in batches.
- Managing transactions and errors.
- Collecting process statistics, such as the number of records processed, inserted, or rejected.

Ingestion does not execute the transformations again. The complete adaptation and validation logic belongs to the transformation service; the ingestion check acts as a final safeguard.

### 3.8. Metadata Registration and Traceability

The platform records the information required to locate the dataset and understand its provenance:

- **Logical models and versions:** definition of the destination structure used.
- **Datasets:** descriptive information and location of the physical table.
- **Sources:** provenance of the incorporated file or dataset.
- **Ingestion jobs:** status, timestamps, counters, and errors.
- **Transformation history:** operations performed and their relationship with the ingestion job.

When a dataset is split during the inspection stage, the relationship between the resulting datasets and the original file or dataset must be preserved.

## 4. Component Responsibilities

| Component | Main Responsibility |
|---|---|
| Preliminary inspection | Technically describe the file, its layers, fields, CRS, and geometries. |
| AI / Model analysis | Recommend a logical model and propose field mappings and adaptations. |
| User interface | Display proposals and allow users to approve or reject them. |
| `transformation_service` | Execute approved transformations and validate the complete result. |
| `thematic_table_service` | Create the physical destination structure in PostgreSQL/PostGIS. |
| `ingestion_service` | Perform the final compatibility check and insert the data. |
| Metadata services | Register models, datasets, sources, jobs, and history. |

## 5. Design Principles and Limitations

1. **User control:** Relevant decisions proposed by the AI require user approval.
2. **Separation of responsibilities:** Inspection, analysis, transformation, table creation, and ingestion are distinct stages.
3. **Original file preservation:** The platform does not modify the file provided by the user.
4. **Controlled execution:** Python applies transformations through defined and validated logic; the AI does not execute SQL or operate directly on the database.
5. **Explicit compatibility:** The final structure must comply with the approved logical model.
6. **Geometric homogeneity:** Each spatial destination table has a defined geometry type; points, lines, and polygons are not arbitrarily mixed within the same geometry column.
7. **Traceability:** The relationship between the incorporated data, its source, the logical model, and the operations performed is preserved.
8. **Errors before inconsistent data:** If a transformation cannot guarantee a compatible result, ingestion does not proceed.

## 6. Scope of Geometric Conversions

In the first version, priority is given to strict geometry type validation and CRS transformation. Conversions that could alter the meaning or cardinality of the data are not performed automatically.

Some straightforward conversions could be considered in the future under explicit rules. For example, a `Polygon` could be represented as a `MultiPolygon` containing a single component. However, automatically splitting a `MultiPolygon` into multiple records would change the cardinality and require an explicit decision.

---

*Functional architecture document describing the dataset onboarding process. It outlines the intended workflow and the responsibilities of its components; it does not imply that all stages have already been implemented.*
