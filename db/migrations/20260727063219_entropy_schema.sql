-- migrate:up
CREATE TABLE "categories"
(
    "id"          varchar(36) PRIMARY KEY NOT NULL,
    "name"        varchar(128) UNIQUE     NOT NULL,
    "description" varchar(255)
);

CREATE TABLE "fields"
(
    "id"   varchar(36) PRIMARY KEY NOT NULL,
    "name" varchar(255) UNIQUE     NOT NULL
);

CREATE TABLE "field_keywords"
(
    "id"       varchar(36) PRIMARY KEY NOT NULL,
    "field_id" varchar(36)             NOT NULL,
    "keyword"  varchar(255)            NOT NULL,
    "language" varchar(8)              NOT NULL DEFAULT 'EN'
);

CREATE TABLE "institutions"
(
    "id"   varchar(36) PRIMARY KEY NOT NULL,
    "name" varchar(255)            NOT NULL
);

CREATE TABLE "researches"
(
    "id"          varchar(36) PRIMARY KEY NOT NULL,
    "title"       varchar(255)            NOT NULL,
    "abstract"    text,
    "year"        int                     NOT NULL,
    "field_id"    varchar(36),
    "category_id" varchar(36),
    "unit"        varchar(255),
    "cluster"     varchar(255),
    "start_at"    date,
    "finish_at"   date,
    "created_at"  timestamp DEFAULT CURRENT_TIMESTAMP,
    "updated_at"  timestamp DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE "authors"
(
    "id"   varchar(36) PRIMARY KEY NOT NULL,
    "name" varchar(255)            NOT NULL,
    "nidn" varchar(255)
);

CREATE TABLE "research_authors"
(
    "research_id" varchar(36) NOT NULL,
    "author_id"   varchar(36) NOT NULL,
    "role"        varchar(128),
    PRIMARY KEY ("research_id", "author_id")
);

CREATE TABLE "research_institutions"
(
    "research_id"    varchar(36) NOT NULL,
    "institution_id" varchar(36) NOT NULL,
    PRIMARY KEY ("research_id", "institution_id")
);

CREATE TABLE "validation_batches"
(
    "id"                   varchar(36) PRIMARY KEY NOT NULL,
    "name"                 varchar(128)            NOT NULL,
    "model_version"        varchar(64)             NOT NULL,
    "input_type"           varchar(16)             NOT NULL,
    "confidence_threshold" double precision        NOT NULL,
    "gap_threshold"        double precision        NOT NULL,
    "entropy_threshold"    double precision        NOT NULL,
    "config_snapshot"      text,
    "total_records"        int                              DEFAULT 0,
    "clear_count"          int                              DEFAULT 0,
    "ambiguous_count"      int                              DEFAULT 0,
    "uncategorized_count"  int                              DEFAULT 0,
    "entropy_count"        int                              DEFAULT 0,
    "is_active"            boolean                 NOT NULL DEFAULT false,
    "notes"                text,
    "created_at"           timestamp                        DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE "entropy_keywords"
(
    "id"       varchar(36) PRIMARY KEY NOT NULL,
    "field_id" varchar(36)             NOT NULL,
    "keyword"  varchar(255)            NOT NULL,
    "language" varchar(8)              NOT NULL DEFAULT 'EN'
);

CREATE TABLE "validation_flags"
(
    "id"                     varchar(36) PRIMARY KEY            NOT NULL,
    "research_id"            varchar(36)                        NOT NULL,
    "batch_id"               varchar(36)                        NOT NULL,
    "predicted_field_id"     varchar(36),
    "confidence_score"       double precision,
    "alt_field_id"           varchar(36),
    "alt_score"              double precision,
    "gap"                    double precision,
    "status"                 varchar(32) DEFAULT 'Uncategorized',
    "reason"                 text,
    "is_entropy"             boolean     DEFAULT false,
    "entropy_score"          double precision,
    "top_entropy_keyword_id" varchar(36),
    "classification_source"  varchar(32) DEFAULT 'ml_embedding' NOT NULL,
    "is_manually_verified"   boolean     DEFAULT false          NOT NULL,
    "input_type_used"        varchar(16)                        NOT NULL DEFAULT 'title',
    "detected_language"      varchar(8),
    "created_at"             timestamp   DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT "uq_research_batch" UNIQUE ("research_id", "batch_id")
);

CREATE TABLE "ml_config"
(
    "key"         varchar(64) PRIMARY KEY NOT NULL,
    "value"       double precision        NOT NULL,
    "description" varchar(255),
    "updated_at"  timestamp DEFAULT CURRENT_TIMESTAMP
);

-- Indexes
CREATE INDEX "idx_field_keywords_field" ON "field_keywords" ("field_id");
CREATE INDEX "idx_field_keywords_lookup" ON "field_keywords" ("field_id", "keyword");

CREATE INDEX "idx_researches_year" ON "researches" ("year");
CREATE INDEX "idx_researches_field_id" ON "researches" ("field_id");
CREATE INDEX "idx_researches_cat_id" ON "researches" ("category_id");

CREATE INDEX "idx_research_authors_author" ON "research_authors" ("author_id");
CREATE INDEX "idx_research_inst_institution" ON "research_institutions" ("institution_id");

CREATE INDEX "idx_batches_active" ON "validation_batches" ("is_active");
CREATE UNIQUE INDEX "idx_one_active_batch" ON "validation_batches" ("is_active") WHERE "is_active" = true;

CREATE INDEX "idx_entropy_keywords_field" ON "entropy_keywords" ("field_id");

CREATE INDEX "idx_validation_batch_status" ON "validation_flags" ("batch_id", "status");
CREATE INDEX "idx_validation_batch_lookup" ON "validation_flags" ("batch_id", "predicted_field_id", "status");
CREATE INDEX "idx_validation_entropy" ON "validation_flags" ("batch_id", "is_entropy");

-- Foreign Keys
ALTER TABLE "field_keywords"
    ADD FOREIGN KEY ("field_id") REFERENCES "fields" ("id") DEFERRABLE INITIALLY IMMEDIATE;

ALTER TABLE "researches"
    ADD FOREIGN KEY ("field_id") REFERENCES "fields" ("id") DEFERRABLE INITIALLY IMMEDIATE;
ALTER TABLE "researches"
    ADD FOREIGN KEY ("category_id") REFERENCES "categories" ("id") DEFERRABLE INITIALLY IMMEDIATE;

ALTER TABLE "research_authors"
    ADD FOREIGN KEY ("research_id") REFERENCES "researches" ("id") ON DELETE CASCADE DEFERRABLE INITIALLY IMMEDIATE;
ALTER TABLE "research_authors"
    ADD FOREIGN KEY ("author_id") REFERENCES "authors" ("id") ON DELETE CASCADE DEFERRABLE INITIALLY IMMEDIATE;

ALTER TABLE "research_institutions"
    ADD FOREIGN KEY ("research_id") REFERENCES "researches" ("id") ON DELETE CASCADE DEFERRABLE INITIALLY IMMEDIATE;
ALTER TABLE "research_institutions"
    ADD FOREIGN KEY ("institution_id") REFERENCES "institutions" ("id") ON DELETE CASCADE DEFERRABLE INITIALLY IMMEDIATE;

ALTER TABLE "entropy_keywords"
    ADD FOREIGN KEY ("field_id") REFERENCES "fields" ("id") DEFERRABLE INITIALLY IMMEDIATE;

ALTER TABLE "validation_flags"
    ADD FOREIGN KEY ("research_id") REFERENCES "researches" ("id") ON DELETE CASCADE DEFERRABLE INITIALLY IMMEDIATE;
ALTER TABLE "validation_flags"
    ADD FOREIGN KEY ("batch_id") REFERENCES "validation_batches" ("id") ON DELETE CASCADE DEFERRABLE INITIALLY IMMEDIATE;
ALTER TABLE "validation_flags"
    ADD FOREIGN KEY ("predicted_field_id") REFERENCES "fields" ("id") DEFERRABLE INITIALLY IMMEDIATE;
ALTER TABLE "validation_flags"
    ADD FOREIGN KEY ("alt_field_id") REFERENCES "fields" ("id") DEFERRABLE INITIALLY IMMEDIATE;
ALTER TABLE "validation_flags"
    ADD FOREIGN KEY ("top_entropy_keyword_id") REFERENCES "entropy_keywords" ("id") DEFERRABLE INITIALLY IMMEDIATE;

-- migrate:down
DROP TABLE IF EXISTS "validation_flags" CASCADE;
DROP TABLE IF EXISTS "entropy_keywords" CASCADE;
DROP TABLE IF EXISTS "field_keywords" CASCADE;
DROP TABLE IF EXISTS "validation_batches" CASCADE;
DROP TABLE IF EXISTS "research_institutions" CASCADE;
DROP TABLE IF EXISTS "research_authors" CASCADE;
DROP TABLE IF EXISTS "researches" CASCADE;
DROP TABLE IF EXISTS "authors" CASCADE;
DROP TABLE IF EXISTS "institutions" CASCADE;
DROP TABLE IF EXISTS "fields" CASCADE;
DROP TABLE IF EXISTS "categories" CASCADE;
DROP TABLE IF EXISTS "ml_config" CASCADE;
