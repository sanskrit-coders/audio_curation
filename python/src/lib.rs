use pyo3::prelude::*;

#[pyfunction]
#[pyo3(signature = (length_value=None, default=600))]
fn parse_length_secs_py(length_value: Option<&str>, default: i32) -> i32 {
    audio_curation::podcast_rss::parse_length_secs(length_value, default)
}

#[pymodule]
fn _core(m: &Bound<'_, PyModule>) -> PyResult<()> {
    m.add_function(wrap_pyfunction!(parse_length_secs_py, m)?)?;
    m.add("DEFAULT_LENGTH_SECS", audio_curation::podcast_rss::DEFAULT_LENGTH_SECS)?;
    Ok(())
}
