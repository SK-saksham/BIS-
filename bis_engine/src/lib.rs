use pyo3::prelude::*;
use rayon::prelude::*;
use regex::Regex;
use serde::{Deserialize, Serialize};

#[derive(Serialize, Deserialize)]
pub struct PageMetadata {
    pub page_num: i32,
    pub text: String,
    pub standards_found: Vec<String>,
}

#[pyfunction]
fn process_pages_parallel(pages_data: Vec<(i32, String)>) -> PyResult<String> {
    // Robust Regex for BIS Standards that can span newlines or use different separators
    // Matches "IS", followed by optional whitespace/newlines, then digits, colons, hyphens, or spaces
    let is_pattern = Regex::new(r"IS[\s\n]*(\d+[\s\n]*[:\.\-][\s\n]*\d+|\d+)").unwrap();

    // Process pages in parallel using Rayon
    let results: Vec<PageMetadata> = pages_data
        .into_par_iter()
        .map(|(page_num, text)| {
            // Find all standards
            let standards: Vec<String> = is_pattern
                .find_iter(&text)
                .map(|m| {
                    // Clean up the match (remove internal newlines for consistency)
                    m.as_str().replace('\n', " ").trim().to_string()
                })
                .collect::<std::collections::HashSet<_>>() // Dedup
                .into_iter()
                .collect();

            PageMetadata {
                page_num,
                text,
                standards_found: standards,
            }
        })
        .collect();

    // Serialize to JSON
    let json_res = serde_json::to_string(&results).unwrap();
    Ok(json_res)
}

#[pymodule]
fn bis_engine(m: &Bound<'_, PyModule>) -> PyResult<()> {
    m.add_function(wrap_pyfunction!(process_pages_parallel, m)?)?;
    Ok(())
}
