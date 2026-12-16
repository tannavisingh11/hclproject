-- Oracle 12c+ : star schema for HR salary & hiring analytics
BEGIN
  FOR t IN (SELECT table_name FROM user_tables WHERE table_name IN
            ('FACT_EMPLOYEE','DIM_JOB','DIM_DATE','DIM_DEPARTMENT','DQ_ISSUE_LOG')) LOOP
    EXECUTE IMMEDIATE 'DROP TABLE ' || t.table_name || ' CASCADE CONSTRAINTS';
  END LOOP;
END;
/

CREATE TABLE dim_department (
  department_key  NUMBER(3)     CONSTRAINT pk_dim_department PRIMARY KEY,
  department_name VARCHAR2(60)  NOT NULL CONSTRAINT uq_department_name UNIQUE
);

CREATE TABLE dim_job (
  job_key        NUMBER(4)     CONSTRAINT pk_dim_job PRIMARY KEY,
  job_title      VARCHAR2(80)  NOT NULL,
  department_key NUMBER(3)     NOT NULL CONSTRAINT fk_job_dept REFERENCES dim_department(department_key)
);

CREATE TABLE dim_date (
  date_key    NUMBER(8)    CONSTRAINT pk_dim_date PRIMARY KEY,   -- YYYYMMDD
  full_date   DATE         NOT NULL,
  year_num    NUMBER(4)    NOT NULL,
  quarter_num NUMBER(1)    NOT NULL,
  month_num   NUMBER(2)    NOT NULL,
  month_name  VARCHAR2(3)  NOT NULL,
  year_month  VARCHAR2(7)  NOT NULL                              -- YYYY-MM
);

CREATE TABLE fact_employee (
  employee_id       VARCHAR2(10) CONSTRAINT pk_fact_employee PRIMARY KEY,   -- uniqueness enforced here
  department_key    NUMBER(3)    NOT NULL CONSTRAINT fk_fe_dept REFERENCES dim_department(department_key),
  job_key           NUMBER(4)    NOT NULL CONSTRAINT fk_fe_job  REFERENCES dim_job(job_key),
  hire_date_key     NUMBER(8)    NOT NULL CONSTRAINT fk_fe_date REFERENCES dim_date(date_key),
  salary            NUMBER(12,2) NOT NULL CONSTRAINT ck_fe_salary CHECK (salary > 0),
  salary_band       VARCHAR2(12) NOT NULL,
  salary_band_order NUMBER(1)    NOT NULL,
  status            VARCHAR2(15) NOT NULL
);
CREATE INDEX ix_fe_dept ON fact_employee(department_key);
CREATE INDEX ix_fe_date ON fact_employee(hire_date_key);

CREATE TABLE dq_issue_log (
  issue         VARCHAR2(200),
  rule          VARCHAR2(200),
  rows_affected NUMBER(6),
  action        VARCHAR2(200)
);
